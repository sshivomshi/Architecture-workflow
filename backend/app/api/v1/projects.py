"""Project management endpoints with strict organization tenant isolation."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import (
    get_current_user,
    get_project_with_access,
    get_user_organization_ids,
    require_org_membership,
)
from app.database import get_db
from app.models import DrawingFile, Project, User
from app.schemas import (
    FileResponse,
    PaginatedProjectsResponse,
    ProjectCreate,
    ProjectDetailResponse,
    ProjectResponse,
    ProjectUpdate,
)
from app.services import get_storage_adapter, record_audit_event

router = APIRouter(prefix="/projects", tags=["projects"])


def _to_project_response(db: Session, project: Project) -> ProjectResponse:
    file_count = db.scalar(
        select(func.count(DrawingFile.id)).where(DrawingFile.project_id == project.id)
    ) or 0
    return ProjectResponse(
        id=project.id,
        organization_id=project.organization_id,
        created_by_id=project.created_by_id,
        name=project.name,
        description=project.description,
        building_type=project.building_type,
        status=project.status,
        file_count=file_count,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    if payload.organization_id is not None:
        org_id = payload.organization_id
        require_org_membership(db, current_user, org_id, allowed_roles={"owner", "admin", "member"})
    else:
        org_ids = get_user_organization_ids(db, current_user.id)
        if not org_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User does not belong to any organization",
            )
        org_id = org_ids[0]

    project = Project(
        organization_id=org_id,
        created_by_id=current_user.id,
        name=payload.name.strip(),
        description=payload.description.strip() if payload.description else None,
        building_type=payload.building_type,
        status="draft",
    )
    db.add(project)
    db.flush()

    record_audit_event(
        db,
        action="project.created",
        resource_type="project",
        resource_id=str(project.id),
        user_id=current_user.id,
        organization_id=org_id,
        details={"name": project.name, "building_type": project.building_type},
    )
    db.commit()
    db.refresh(project)
    return _to_project_response(db, project)


@router.get("", response_model=PaginatedProjectsResponse)
def list_projects(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedProjectsResponse:
    org_ids = get_user_organization_ids(db, current_user.id)
    if not org_ids:
        return PaginatedProjectsResponse(items=[], total=0, page=page, page_size=page_size)

    total = db.scalar(
        select(func.count(Project.id)).where(Project.organization_id.in_(org_ids))
    ) or 0

    stmt = (
        select(Project)
        .where(Project.organization_id.in_(org_ids))
        .order_by(Project.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    projects = list(db.scalars(stmt).all())
    items = [_to_project_response(db, p) for p in projects]
    return PaginatedProjectsResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectDetailResponse:
    project = get_project_with_access(db, current_user, project_id)
    files_stmt = (
        select(DrawingFile)
        .where(DrawingFile.project_id == project.id)
        .order_by(DrawingFile.created_at.desc())
    )
    files = list(db.scalars(files_stmt).all())
    base = _to_project_response(db, project)
    return ProjectDetailResponse(
        **base.model_dump(),
        files=[FileResponse.model_validate(f) for f in files],
    )


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    project = get_project_with_access(db, current_user, project_id)
    require_org_membership(
        db, current_user, project.organization_id, allowed_roles={"owner", "admin", "member"}
    )

    if payload.name is not None:
        project.name = payload.name.strip()
    if payload.description is not None:
        project.description = payload.description.strip() or None
    if payload.building_type is not None:
        project.building_type = payload.building_type

    record_audit_event(
        db,
        action="project.updated",
        resource_type="project",
        resource_id=str(project.id),
        user_id=current_user.id,
        organization_id=project.organization_id,
    )
    db.commit()
    db.refresh(project)
    return _to_project_response(db, project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    project = get_project_with_access(db, current_user, project_id)
    require_org_membership(
        db, current_user, project.organization_id, allowed_roles={"owner", "admin", "member"}
    )

    storage_keys = list(
        db.scalars(select(DrawingFile.storage_key).where(DrawingFile.project_id == project.id)).all()
    )

    record_audit_event(
        db,
        action="project.deleted",
        resource_type="project",
        resource_id=str(project.id),
        user_id=current_user.id,
        organization_id=project.organization_id,
        details={"name": project.name, "deleted_file_count": len(storage_keys)},
    )
    db.delete(project)
    db.commit()

    storage = get_storage_adapter()
    for key in storage_keys:
        storage.delete(key)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
