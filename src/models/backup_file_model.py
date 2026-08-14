"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup File Data Model
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class BackupFileModel:
    """Represents one file belonging to a backup."""

    backup_file_id: int | None
    backup_id: int

    local_path: str
    relative_path: str
    s3_key: str

    file_size: int = 0
    upload_status: str = "PENDING"

    sha256_hash: str | None = None

    version_id: str | None = None
    etag: str | None = None
    timestamp: datetime | None = None

    @property
    def upload_succeeded(self) -> bool:
        """Return True when the file was uploaded successfully."""
        return self.upload_status == "SUCCESS"

    @property
    def upload_failed(self) -> bool:
        """Return True when the file upload failed."""
        return self.upload_status == "FAILED"

    def mark_success(
        self,
        version_id: str | None = None,
        etag: str | None = None,
        timestamp: datetime | None = None,
    ) -> None:
        """
        Mark the file upload as successful.

        Args:
            version_id: S3 object version ID when available.
            etag: S3 object ETag when available.
            timestamp: S3 object timestamp when available.
        """
        self.upload_status = "SUCCESS"
        self.version_id = version_id
        self.etag = etag
        self.timestamp = timestamp or datetime.now()

    def mark_failed(self) -> None:
        """Mark the file upload as failed."""
        self.upload_status = "FAILED"