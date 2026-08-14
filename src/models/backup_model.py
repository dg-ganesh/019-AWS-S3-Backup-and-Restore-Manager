"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup Data Model
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class BackupModel:
    """Represents one logical backup operation."""

    backup_id: int | None
    source_path: str
    s3_bucket: str
    s3_prefix: str

    start_time: datetime
    end_time: datetime | None = None

    total_files: int = 0
    successful_files: int = 0
    failed_files: int = 0
    total_bytes: int = 0

    status: str = "RUNNING"

    @property
    def is_complete(self) -> bool:
        """Return True when the backup has completed."""
        return self.status in {
            "COMPLETED",
            "COMPLETED_WITH_ERRORS",
            "FAILED",
        }

    @property
    def is_successful(self) -> bool:
        """Return True when all backup files completed successfully."""
        return (
            self.status == "COMPLETED"
            and self.failed_files == 0
        )

    @property
    def duration_seconds(self) -> float | None:
        """
        Return backup duration in seconds.

        Returns:
            Duration in seconds when the backup has ended,
            otherwise None.
        """
        if self.end_time is None:
            return None

        return (
            self.end_time - self.start_time
        ).total_seconds()

    def mark_completed(
        self,
        total_files: int,
        successful_files: int,
        failed_files: int,
        total_bytes: int,
        end_time: datetime | None = None,
    ) -> None:
        """
        Mark the backup as completed.

        Args:
            total_files: Number of files processed.
            successful_files: Number of successful uploads.
            failed_files: Number of failed uploads.
            total_bytes: Total size of processed files.
            end_time: Backup completion time.
        """
        self.total_files = total_files
        self.successful_files = successful_files
        self.failed_files = failed_files
        self.total_bytes = total_bytes
        self.end_time = end_time or datetime.now()

        if failed_files == 0:
            self.status = "COMPLETED"
        elif successful_files > 0:
            self.status = "COMPLETED_WITH_ERRORS"
        else:
            self.status = "FAILED"

    def mark_failed(
        self,
        end_time: datetime | None = None,
    ) -> None:
        """
        Mark the backup as failed.

        Args:
            end_time: Backup failure time.
        """
        self.end_time = end_time or datetime.now()
        self.status = "FAILED"