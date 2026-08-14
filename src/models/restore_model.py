"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore Model
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class RestoreFileResult:
    """Represents the restore and verification result for one file."""

    relative_path: str

    local_path: str

    status: str = "PENDING"

    message: str = ""

    expected_size: int | None = None

    actual_size: int | None = None

    expected_sha256: str | None = None

    actual_sha256: str | None = None

    verified: bool = False


@dataclass
class RestoreModel:
    """Represents a restore operation and its results."""

    restore_id: int | None = None

    backup_id: int = 0

    source_bucket: str = ""
    source_prefix: str = ""

    destination_path: str = ""

    start_time: datetime | None = None
    end_time: datetime | None = None

    total_files: int = 0
    successful_files: int = 0
    failed_files: int = 0
    total_bytes: int = 0

    status: str = "PENDING"

    error_message: str | None = None

    restored_files: list[str] = field(
        default_factory=list
    )

    verification_results: list[RestoreFileResult] = field(
        default_factory=list
    )

    def mark_started(self) -> None:
        """Mark the restore operation as started."""
        self.start_time = datetime.now()
        self.status = "RUNNING"

    def mark_completed(
        self,
        total_files: int,
        successful_files: int,
        failed_files: int,
        total_bytes: int,
        end_time: datetime | None = None,
    ) -> None:
        """
        Mark the restore operation as completed.

        Args:
            total_files: Number of files processed.
            successful_files: Number successfully restored
                and verified.
            failed_files: Number that failed restoration
                or verification.
            total_bytes: Total bytes successfully processed.
            end_time: Optional completion timestamp.
        """
        self.total_files = total_files
        self.successful_files = successful_files
        self.failed_files = failed_files
        self.total_bytes = total_bytes

        self.end_time = (
            end_time
            if end_time is not None
            else datetime.now()
        )

        if failed_files == 0:
            self.status = "COMPLETED"
        elif successful_files > 0:
            self.status = "COMPLETED_WITH_ERRORS"
        else:
            self.status = "FAILED"

    def mark_failed(
        self,
        error_message: str,
        end_time: datetime | None = None,
    ) -> None:
        """
        Mark the restore operation as failed.

        Args:
            error_message: Description of the failure.
            end_time: Optional failure timestamp.
        """
        self.status = "FAILED"

        self.error_message = error_message

        self.end_time = (
            end_time
            if end_time is not None
            else datetime.now()
        )

    def add_restored_file(
        self,
        file_path: str,
    ) -> None:
        """
        Record a successfully restored file.

        Args:
            file_path: Local path of the restored file.
        """
        self.restored_files.append(
            file_path
        )

    def add_verification_result(
        self,
        result: RestoreFileResult,
    ) -> None:
        """
        Record the verification result for one file.

        Args:
            result: File-level restore verification result.
        """
        self.verification_results.append(
            result
        )

    @property
    def verified_files(self) -> int:
        """Return the number of successfully verified files."""
        return sum(
            1
            for result in self.verification_results
            if result.verified
        )

    @property
    def verification_failures(self) -> int:
        """Return the number of failed file verifications."""
        return sum(
            1
            for result in self.verification_results
            if not result.verified
        )

    @property
    def verification_complete(self) -> bool:
        """
        Return True when all processed files have been verified.

        Returns:
            True when every processed file has a verification
            result and all verification results succeeded.
        """
        if self.total_files == 0:
            return False

        if len(self.verification_results) != self.total_files:
            return False

        return self.verification_failures == 0

    @property
    def duration_seconds(self) -> float | None:
        """
        Return restore duration in seconds.

        Returns:
            Duration in seconds, or None if timing information
            is incomplete.
        """
        if (
            self.start_time is None
            or self.end_time is None
        ):
            return None

        return (
            self.end_time - self.start_time
        ).total_seconds()

    @property
    def success_rate(self) -> float:
        """
        Return the restore success percentage.

        Returns:
            Success percentage from 0 to 100.
        """
        if self.total_files == 0:
            return 0.0

        return (
            self.successful_files
            / self.total_files
        ) * 100