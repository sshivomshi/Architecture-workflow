"""Private object storage abstraction.

Uses LocalStorageAdapter in development so files are kept immutable and outside
the public web root. An S3-compatible adapter can be plugged in without
changing API or business logic.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

from app.config import get_settings


class StorageAdapter(ABC):
    @abstractmethod
    def save_bytes(self, storage_key: str, data: bytes) -> None:
        """Persist immutable raw bytes under the given storage key."""

    @abstractmethod
    def read_bytes(self, storage_key: str) -> bytes:
        """Read raw bytes stored under the given key."""

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Return True if the object exists in private storage."""

    @abstractmethod
    def delete(self, storage_key: str) -> None:
        """Delete an object if it exists (used when a project is deleted)."""

    @abstractmethod
    def resolve_local_path(self, storage_key: str) -> Path:
        """Return local filesystem path (only for local adapter)."""


class LocalStorageAdapter(StorageAdapter):
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir.resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, storage_key: str) -> Path:
        if ".." in storage_key or storage_key.startswith(("/", "\\")):
            raise ValueError("Invalid storage key")
        target = (self.root_dir / storage_key).resolve()
        if not str(target).startswith(str(self.root_dir)):
            raise ValueError("Storage key escapes storage root")
        return target

    def save_bytes(self, storage_key: str, data: bytes) -> None:
        target = self._safe_path(storage_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        # Never silently overwrite an existing immutable original file
        if target.exists():
            raise FileExistsError(f"Object already exists for key {storage_key}")
        target.write_bytes(data)

    def read_bytes(self, storage_key: str) -> bytes:
        return self._safe_path(storage_key).read_bytes()

    def exists(self, storage_key: str) -> bool:
        return self._safe_path(storage_key).is_file()

    def delete(self, storage_key: str) -> None:
        target = self._safe_path(storage_key)
        if target.is_file():
            target.unlink()

    def resolve_local_path(self, storage_key: str) -> Path:
        return self._safe_path(storage_key)

    def open_stream(self, storage_key: str) -> BinaryIO:
        return self._safe_path(storage_key).open("rb")


def get_storage_adapter() -> StorageAdapter:
    settings = get_settings()
    if settings.storage_backend == "local":
        return LocalStorageAdapter(settings.storage_root)
    raise NotImplementedError(
        "S3 storage adapter is planned for Milestone 8. Set STORAGE_BACKEND=local for now."
    )
