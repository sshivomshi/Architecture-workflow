"""Drawing upload, completion verification, listing, and authorized download endpoints."""

import uuid
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_project_with_access, require_org_membership
from app.config import get_settings
from app.database import get_db
from app.models import DrawingFile, User
from app.schemas import FileCompleteResponse, FileResponse
from app.services import (
    FileValidationError,
    compute_sha256,
    get_storage_adapter,
    record_audit_event,
    validate_and_inspect_upload,
)

router = APIRouter(tags=["files"])


@router.post(
    "/projects/{project_id}/files",
    response_model=FileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_project_file(
    project_id: UUID,
    upload: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    project = get_project_with_access(db, current_user, project_id)
    require_org_membership(
        db, current_user, project.organization_id, allowed_roles={"owner", "admin", "member"}
    )
    settings = get_settings()

    # Read in chunks and abort early if file exceeds configured upload limit
    chunks: list[bytes] = []
    total_read = 0
    chunk_size = 1024 * 1024  # 1 MB
    while True:
        chunk = await upload.read(chunk_size)
        if not chunk:
            break
        total_read += len(chunk)
        if total_read > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB.",
            )
        chunks.append(chunk)
    data = b"".join(chunks)
    try:
        inspected = validate_and_inspect_upload(
            filename=upload.filename or "drawing",
            content_type=upload.content_type,
            data=data,
            max_size_bytes=settings.max_upload_size_bytes,
        )
    except FileValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    file_id = uuid.uuid4()
    ext = Path(inspected.safe_filename).suffix.lower()
    # Store immutably under server-generated UUID key (never user filename)
    storage_key = f"originals/{project.organization_id}/{project.id}/{file_id}{ext}"

    storage = get_storage_adapter()
    storage.save_bytes(storage_key, data)

    drawing = DrawingFile(
        id=file_id,
        project_id=project.id,
        uploaded_by_id=current_user.id,
        original_filename=inspected.safe_filename,
        mime_type=inspected.mime_type,
        source_format=inspected.source_format,
        file_size_bytes=inspected.file_size_bytes,
        sha256_checksum=inspected.sha256_checksum,
        storage_key=storage_key,
        page_count=inspected.page_count,
        image_width=inspected.image_width,
        image_height=inspected.image_height,
        processing_status="uploaded",
        metadata_json=inspected.metadata,
    )
    try:
        db.add(drawing)
        record_audit_event(
            db,
            action="file.uploaded",
            resource_type="file",
            resource_id=str(drawing.id),
            user_id=current_user.id,
            organization_id=project.organization_id,
            details={
                "project_id": str(project.id),
                "source_format": inspected.source_format,
                "file_size_bytes": inspected.file_size_bytes,
                "sha256": inspected.sha256_checksum,
            },
        )
        db.commit()
        db.refresh(drawing)
    except Exception:
        db.rollback()
        storage.delete(storage_key)
        raise
    return FileResponse.model_validate(drawing)


@router.get("/projects/{project_id}/files", response_model=list[FileResponse])
def list_project_files(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FileResponse]:
    project = get_project_with_access(db, current_user, project_id)
    stmt = (
        select(DrawingFile)
        .where(DrawingFile.project_id == project.id)
        .order_by(DrawingFile.created_at.desc())
    )
    return [FileResponse.model_validate(f) for f in db.scalars(stmt).all()]


@router.post("/files/{file_id}/complete", response_model=FileCompleteResponse)
def complete_file_upload(
    file_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileCompleteResponse:
    drawing = db.get(DrawingFile, file_id)
    if drawing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    project = get_project_with_access(db, current_user, drawing.project_id)
    require_org_membership(
        db, current_user, project.organization_id, allowed_roles={"owner", "admin", "member"}
    )
    storage = get_storage_adapter()
    if not storage.exists(drawing.storage_key):
        drawing.processing_status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Stored file object is missing",
        )

    stored_bytes = storage.read_bytes(drawing.storage_key)
    actual_checksum = compute_sha256(stored_bytes)
    if actual_checksum != drawing.sha256_checksum:
        drawing.processing_status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="File integrity check failed (SHA-256 mismatch)",
        )

    drawing.processing_status = "completed"
    if project.status == "draft":
        project.status = "uploaded"

    record_audit_event(
        db,
        action="file.completed",
        resource_type="file",
        resource_id=str(drawing.id),
        user_id=current_user.id,
        organization_id=project.organization_id,
        details={"sha256_verified": True},
    )
    db.commit()
    db.refresh(drawing)
    return FileCompleteResponse(
        file=FileResponse.model_validate(drawing),
        verified=True,
        message="File integrity verified and upload finalized.",
    )


@router.get("/files/{file_id}/download")
def download_file(
    file_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    drawing = db.get(DrawingFile, file_id)
    if drawing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    get_project_with_access(db, current_user, drawing.project_id)
    storage = get_storage_adapter()
    if not storage.exists(drawing.storage_key):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored file object not found",
        )

    data = storage.read_bytes(drawing.storage_key)
    return Response(
        content=data,
        media_type=drawing.mime_type,
        headers={
            "Content-Disposition": f'attachment; filename="{drawing.original_filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
