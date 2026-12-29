"""Authentication endpoints: register, login, and current user."""

import re
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models import Membership, Organization, User
from app.schemas import (
    LoginRequest,
    OrganizationSummary,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services import record_audit_event

router = APIRouter(prefix="/auth", tags=["auth"])


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60] or "workspace"
    return f"{base}-{uuid.uuid4().hex[:6]}"


def _build_user_response(db: Session, user: User) -> UserResponse:
    stmt = (
        select(Organization, Membership.role)
        .join(Membership, Membership.organization_id == Organization.id)
        .where(Membership.user_id == user.id)
    )
    orgs = [
        OrganizationSummary(id=org.id, name=org.name, slug=org.slug, role=role)
        for org, role in db.execute(stmt).all()
    ]
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        created_at=user.created_at,
        organizations=orgs,
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = payload.email.lower().strip()
    existing = db.scalar(select(User).where(User.email == email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.flush()

    org_name = (payload.organization_name or f"{user.full_name}'s Workspace").strip()
    org = Organization(name=org_name, slug=_slugify(org_name))
    db.add(org)
    db.flush()

    membership = Membership(user_id=user.id, organization_id=org.id, role="owner")
    db.add(membership)

    record_audit_event(
        db,
        action="user.registered",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
        organization_id=org.id,
        details={"email": email},
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=_build_user_response(db, user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = payload.email.lower().strip()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(payload.password, user.hashed_password):
        record_audit_event(
            db,
            action="user.login_failed",
            resource_type="user",
            resource_id=str(user.id) if user else None,
            user_id=user.id if user else None,
            details={"email": email},
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    record_audit_event(
        db,
        action="user.login",
        resource_type="user",
        resource_id=str(user.id),
        user_id=user.id,
    )
    db.commit()

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=_build_user_response(db, user))


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    return _build_user_response(db, current_user)
