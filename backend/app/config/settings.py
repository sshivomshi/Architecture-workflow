"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = "development"
    log_level: str = "INFO"

    # Database
    database_url: str = (
        "postgresql+psycopg://plan2bim:change_me_local_dev_only@localhost:5432/plan2bim"
    )

    # Redis (used in Milestone 2+)
    redis_url: str = "redis://localhost:6379/0"

    # Security / JWT
    jwt_secret_key: str = "dev-only-replace-with-strong-random-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # Storage
    storage_backend: str = "local"
    local_storage_path: str = "./storage"
    max_upload_size_mb: int = 50

    # CORS
    cors_origins: str = "http://localhost:3000"

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def storage_root(self) -> Path:
        return Path(self.local_storage_path).resolve()

    @field_validator("storage_backend")
    @classmethod
    def validate_storage_backend(cls, v: str) -> str:
        allowed = {"local", "s3"}
        if v not in allowed:
            raise ValueError(f"storage_backend must be one of {sorted(allowed)}")
        return v

    def validate_production_secrets(self) -> None:
        if self.environment.lower() != "development":
            if (
                self.jwt_secret_key == "dev-only-replace-with-strong-random-secret-key"
                or len(self.jwt_secret_key) < 32
            ):
                raise RuntimeError(
                    "JWT_SECRET_KEY must be set to a strong random secret (>= 32 chars) "
                    "outside development."
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()
