"""Pydantic v2 request and response schemas for Milestone 1 API."""

from datetime import datetime
from typing import Any, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

BuildingType = Literal[
    "residential",
    "apartment",
    "commercial",
    "office",
    "institutional",
    "industrial",
    "other",
]


# --- Auth ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    organization_name: Optional[str] = Field(default=None, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class OrganizationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    role: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime
    organizations: list[OrganizationSummary] = Field(default_factory=list)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Projects ---
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    building_type: BuildingType = "residential"
    organization_id: Optional[UUID] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    building_type: Optional[BuildingType] = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    created_by_id: UUID
    name: str
    description: Optional[str]
    building_type: str
    status: str
    file_count: int = 0
    created_at: datetime
    updated_at: datetime


class PaginatedProjectsResponse(BaseModel):
    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int


# --- Files ---
class FileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    original_filename: str
    mime_type: str
    source_format: str
    file_size_bytes: int
    sha256_checksum: str
    page_count: Optional[int]
    image_width: Optional[int]
    image_height: Optional[int]
    processing_status: str
    metadata_json: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ProjectDetailResponse(ProjectResponse):
    files: list[FileResponse] = Field(default_factory=list)


class FileCompleteResponse(BaseModel):
    file: FileResponse
    verified: bool
    message: str


# --- Health ---
class HealthResponse(BaseModel):
    status: str
    environment: str
    database: str
    storage_backend: str
