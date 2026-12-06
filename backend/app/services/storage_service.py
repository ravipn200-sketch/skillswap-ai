import os
import re
import uuid
from pathlib import Path
from typing import Any, Dict, Tuple
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_DOCUMENT_BYTES = 15 * 1024 * 1024

_BLOCKED_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".sh", ".ps1", ".js", ".mjs", ".html", ".htm", ".svg", ".php", ".py",
}

_MAGIC_SIGNATURES: Dict[str, Tuple[bytes, ...]] = {
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/webp": (b"RIFF",),
    "application/pdf": (b"%PDF-",),
}


def validate_upload_content(
    filename: str,
    content: bytes,
    allowed_mime_types: Tuple[str, ...],
    max_bytes: int = MAX_DOCUMENT_BYTES,
) -> str:
    """Validate file size, safe filename, and magic-byte content signature."""
    if not content:
        raise AppException("Uploaded file is empty.", status.HTTP_400_BAD_REQUEST, "EMPTY_FILE")
    if len(content) > max_bytes:
        raise AppException(
            f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB.",
            status.HTTP_413_CONTENT_TOO_LARGE,
            "FILE_TOO_LARGE",
        )

    ext = Path(os.path.basename(filename or "")).suffix.lower()
    if ext in _BLOCKED_EXTENSIONS:
        raise AppException("File type is blocked for security reasons.", status.HTTP_400_BAD_REQUEST, "BLOCKED_FILE_TYPE")

    detected_mime = None
    for mime, sigs in _MAGIC_SIGNATURES.items():
        if any(content.startswith(sig) for sig in sigs):
            detected_mime = mime
            break

    if not detected_mime or detected_mime not in allowed_mime_types:
        raise AppException(
            "File content does not match an allowed format.",
            status.HTTP_400_BAD_REQUEST,
            "INVALID_FILE_CONTENT",
        )
    return detected_mime


def generate_safe_object_key(owner_id: str, category: str, extension: str) -> str:
    """Generate a traversal-safe unique object key."""
    safe_cat = re.sub(r"[^a-z0-9_-]", "", category.lower()) or "general"
    safe_owner = re.sub(r"[^a-zA-Z0-9_-]", "", str(owner_id))
    safe_ext = re.sub(r"[^a-z0-9.]", "", extension.lower())
    return f"{safe_cat}/{safe_owner}/{uuid.uuid4().hex}{safe_ext}"


class S3StorageProvider:
    """S3-compatible managed object storage abstraction with presigned URLs."""

    def _get_client(self) -> Any:
        settings = get_settings()
        if not settings.is_storage_configured:
            raise AppException(
                message="Managed object storage is not configured. Set S3_BUCKET, S3_ACCESS_KEY_ID, and S3_SECRET_ACCESS_KEY.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                error_code="STORAGE_NOT_CONFIGURED",
            )
        try:
            import boto3
        except ImportError as exc:
            raise AppException(
                message="boto3 is required for S3-compatible object storage.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                error_code="STORAGE_DEPENDENCY_MISSING",
            ) from exc

        kwargs: Dict[str, Any] = {
            "region_name": settings.S3_REGION,
            "aws_access_key_id": settings.S3_ACCESS_KEY_ID,
            "aws_secret_access_key": settings.S3_SECRET_ACCESS_KEY,
        }
        if settings.S3_ENDPOINT_URL:
            kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL
        return boto3.client("s3", **kwargs)

    def create_presigned_upload_url(
        self,
        object_key: str,
        content_type: str,
        expires_in: int = 300,
    ) -> str:
        settings = get_settings()
        client = self._get_client()
        return client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.S3_BUCKET,
                "Key": object_key,
                "ContentType": content_type,
            },
            ExpiresIn=expires_in,
        )

    def create_presigned_download_url(
        self,
        object_key: str,
        expires_in: int = 300,
    ) -> str:
        settings = get_settings()
        client = self._get_client()
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.S3_BUCKET, "Key": object_key},
            ExpiresIn=expires_in,
        )

    def delete_object(self, object_key: str) -> None:
        settings = get_settings()
        client = self._get_client()
        client.delete_object(Bucket=settings.S3_BUCKET, Key=object_key)


storage_provider = S3StorageProvider()
