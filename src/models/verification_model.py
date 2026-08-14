"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Verification Model
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class VerificationFileResult:
    """Represents verification results for one file."""

    relative_path: str

    s3_key: str

    expected_size: int | None = None
    actual_size: int | None = None

    expected_etag: str | None = None
    actual_etag: str | None = None

    expected_version_id: str | None = None
    actual_version_id: str | None = None

    status: str = "PENDING"

    message: str = ""

    verified_at: datetime | None = None

    @property
    def size_matches(self) -> bool:
        """Return whether expected and actual sizes match."""
        if (
            self.expected_size is None
            or self.actual_size is None
        ):
            return False

        return (
            self.expected_size
            == self.actual_size
        )

    @property
    def etag_matches(self) -> bool:
        """Return whether expected and actual ETags match."""
        if (
            self.expected_etag is None
            or self.actual_etag is None
        ):
            return False

        return (
            self.expected_etag
            == self.actual_etag
        )

    @property
    def version_matches(self) -> bool:
        """Return whether expected and actual Version IDs match."""
        if (
            self.expected_version_id is None
            or self.actual_version_id is None
        ):
            return False

        return (
            self.expected_version_id
            == self.actual_version_id
        )


@dataclass
class VerificationModel:
    """Represents the result of a backup verification operation."""

    verification_id: int | None = None

    backup_id: int = 0

    bucket: str = ""

    prefix: str = ""

    start_time: datetime | None = None

    end_time: datetime | None = None

    status: str = "PENDING"

    total_files: int = 0

    verified_files: int = 0

    mismatched_files: int = 0

    missing_files: int = 0

    failed_files: int = 0

    total_bytes: int = 0

    message: str = ""

    file_results: list[
        VerificationFileResult
    ] = field(
        default_factory=list
    )

    def mark_started(self) -> None:
        """Mark verification as started."""
        self.start_time = datetime.now()
        self.status = "RUNNING"

    def add_file_result(
        self,
        result: VerificationFileResult,
    ) -> None:
        """Add a file-level verification result."""
        self.file_results.append(result)

        self.total_files = len(
            self.file_results
        )

        if result.status == "VERIFIED":
            self.verified_files += 1

        elif result.status == "MISMATCH":
            self.mismatched_files += 1

        elif result.status == "MISSING":
            self.missing_files += 1

        elif result.status == "FAILED":
            self.failed_files += 1

        if result.actual_size is not None:
            self.total_bytes += (
                result.actual_size
            )

    def mark_completed(
        self,
        end_time: datetime | None = None,
    ) -> None:
        """Mark verification as completed."""
        self.end_time = (
            end_time
            if end_time is not None
            else datetime.now()
        )

        if self.failed_files > 0:
            self.status = "FAILED"

            self.message = (
                "Verification completed with "
                "verification errors."
            )

        elif self.mismatched_files > 0:
            self.status = "MISMATCH"

            self.message = (
                "Verification completed with "
                "file mismatches."
            )

        elif self.missing_files > 0:
            self.status = "MISSING"

            self.message = (
                "Verification completed with "
                "missing files."
            )

        elif (
            self.total_files > 0
            and self.verified_files
            == self.total_files
        ):
            self.status = "VERIFIED"

            self.message = (
                "All backup files verified successfully."
            )

        else:
            self.status = "FAILED"

            self.message = (
                "Verification did not produce "
                "a complete result."
            )

    @property
    def duration_seconds(self) -> float | None:
        """Return verification duration in seconds."""
        if (
            self.start_time is None
            or self.end_time is None
        ):
            return None

        return (
            self.end_time
            - self.start_time
        ).total_seconds()

    @property
    def success_rate(self) -> float:
        """Return percentage of successfully verified files."""
        if self.total_files == 0:
            return 0.0

        return (
            self.verified_files
            / self.total_files
        ) * 100