"""Safe file validation, SHA-256 checksumming, and metadata extraction.

Validates extension, MIME type, file size, and magic bytes so renamed
executables cannot masquerade as PDF/PNG/JPG drawings.
"""

import hashlib
import io
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from PIL import Image

try:
    import pymupdf as fitz
except ImportError:  # pragma: no cover - optional fallback note
    fitz = None

ALLOWED_FORMATS: dict[str, dict[str, Any]] = {
    ".pdf": {
        "source_format": "pdf",
        "mime_types": {"application/pdf"},
        "canonical_mime": "application/pdf",
    },
    ".png": {
        "source_format": "png",
        "mime_types": {"image/png"},
        "canonical_mime": "image/png",
    },
    ".jpg": {
        "source_format": "jpg",
        "mime_types": {"image/jpeg", "image/jpg"},
        "canonical_mime": "image/jpeg",
    },
    ".jpeg": {
        "source_format": "jpg",
        "mime_types": {"image/jpeg", "image/jpg"},
        "canonical_mime": "image/jpeg",
    },
}

PDF_MAGIC = b"%PDF-"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


class FileValidationError(ValueError):
    """Raised when an uploaded file fails security or format checks."""


@dataclass
class InspectedFile:
    safe_filename: str
    source_format: str
    mime_type: str
    file_size_bytes: int
    sha256_checksum: str
    page_count: Optional[int] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    metadata: dict[str, Any] = field(default_factory=dict)


def sanitize_filename(filename: str) -> str:
    """Keep only a safe display basename (never used as a storage path)."""
    basename = Path(filename.replace("\\", "/")).name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]", "_", basename).strip()
    return cleaned[:200] or "drawing"


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _detect_magic(data: bytes) -> Optional[str]:
    if data.startswith(PDF_MAGIC):
        return "pdf"
    if data.startswith(PNG_MAGIC):
        return "png"
    if data.startswith(JPEG_MAGIC):
        return "jpg"
    return None


def validate_and_inspect_upload(
    filename: str,
    content_type: Optional[str],
    data: bytes,
    max_size_bytes: int,
) -> InspectedFile:
    if not data:
        raise FileValidationError("Uploaded file is empty.")

    if len(data) > max_size_bytes:
        limit_mb = max_size_bytes // (1024 * 1024)
        raise FileValidationError(f"File exceeds maximum allowed size of {limit_mb} MB.")

    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_FORMATS:
        raise FileValidationError(
            "Unsupported file format in Milestone 1. Allowed formats: PDF, PNG, JPG/JPEG. "
            "DXF/DWG adapters are planned for Milestone 9."
        )

    fmt_spec = ALLOWED_FORMATS[ext]
    declared_mime = (content_type or "").split(";")[0].strip().lower()
    if declared_mime and declared_mime not in fmt_spec["mime_types"] and declared_mime != "application/octet-stream":
        raise FileValidationError(
            f"MIME type '{declared_mime}' does not match file extension '{ext}'."
        )

    detected_magic = _detect_magic(data)
    if detected_magic != fmt_spec["source_format"]:
        raise FileValidationError(
            f"File contents do not match expected {fmt_spec['source_format'].upper()} signature."
        )

    checksum = compute_sha256(data)
    page_count: Optional[int] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    metadata: dict[str, Any] = {}

    if fmt_spec["source_format"] == "pdf":
        if fitz is not None:
            try:
                doc = fitz.open(stream=data, filetype="pdf")
                page_count = doc.page_count
                if page_count > 0:
                    rect = doc[0].rect
                    metadata["first_page_width_pt"] = round(float(rect.width), 2)
                    metadata["first_page_height_pt"] = round(float(rect.height), 2)
                doc.close()
            except Exception as exc:
                raise FileValidationError(f"Could not parse PDF file: {exc}") from exc
        else:
            metadata["pdf_inspection_note"] = "PyMuPDF not installed; page count pending"
    else:
        try:
            with Image.open(io.BytesIO(data)) as img:
                img.verify()
            with Image.open(io.BytesIO(data)) as img:
                image_width, image_height = img.size
                metadata["color_mode"] = img.mode
                if "dpi" in img.info:
                    dpi = img.info["dpi"]
                    metadata["dpi"] = [round(float(dpi[0]), 1), round(float(dpi[1]), 1)]
        except Image.DecompressionBombError as exc:
            raise FileValidationError(
                "Image dimensions exceed safe decompression limits."
            ) from exc
        except Exception as exc:
            raise FileValidationError(f"Invalid or corrupted image file: {exc}") from exc

    return InspectedFile(
        safe_filename=safe_name,
        source_format=fmt_spec["source_format"],
        mime_type=fmt_spec["canonical_mime"],
        file_size_bytes=len(data),
        sha256_checksum=checksum,
        page_count=page_count,
        image_width=image_width,
        image_height=image_height,
        metadata=metadata,
    )
