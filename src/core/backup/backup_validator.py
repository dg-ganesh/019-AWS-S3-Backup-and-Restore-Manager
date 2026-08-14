"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup Request Validator
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BackupValidationResult:
    """Result of validating a backup request."""

    valid: bool
    errors: tuple[str, ...]

    @property
    def message(self) -> str:
        """Return a human-readable validation message."""
        if self.valid:
            return "Backup request is valid."

        return " ".join(self.errors)


class BackupValidator:
    """Validates business requirements for backup operations."""

    def validate(
        self,
        source_path: str | Path,
        s3_bucket: str,
        s3_prefix: str,
    ) -> BackupValidationResult:
        """
        Validate a backup request.

        Args:
            source_path: Local file or directory to back up.
            s3_bucket: Destination S3 bucket.
            s3_prefix: Destination S3 prefix.

        Returns:
            BackupValidationResult containing validation status
            and any validation errors.
        """
        errors: list[str] = []

        self._validate_source(
            source_path,
            errors,
        )

        self._validate_bucket(
            s3_bucket,
            errors,
        )

        self._validate_prefix(
            s3_prefix,
            errors,
        )

        return BackupValidationResult(
            valid=not errors,
            errors=tuple(errors),
        )

    def _validate_source(
        self,
        source_path: str | Path,
        errors: list[str],
    ) -> None:
        """Validate the local backup source."""
        if not str(source_path).strip():
            errors.append(
                "Backup source path is required."
            )
            return

        path = Path(source_path).expanduser()

        if not path.exists():
            errors.append(
                f"Backup source does not exist: {path}"
            )
            return

        if not path.is_file() and not path.is_dir():
            errors.append(
                f"Backup source is not a file or directory: {path}"
            )

    def _validate_bucket(
        self,
        s3_bucket: str,
        errors: list[str],
    ) -> None:
        """Validate the S3 bucket name input."""
        bucket = s3_bucket.strip()

        if not bucket:
            errors.append(
                "S3 bucket name is required."
            )
            return

        if len(bucket) > 63:
            errors.append(
                "S3 bucket name cannot exceed 63 characters."
            )

        if bucket.startswith("-") or bucket.endswith("-"):
            errors.append(
                "S3 bucket name cannot start or end with a hyphen."
            )

    def _validate_prefix(
        self,
        s3_prefix: str,
        errors: list[str],
    ) -> None:
        """Validate the S3 backup prefix."""
        prefix = s3_prefix.strip()

        if not prefix:
            errors.append(
                "S3 backup prefix is required."
            )
            return

        if prefix.startswith("/"):
            errors.append(
                "S3 backup prefix should not start with '/'."
            )

    def validate_file_count(
        self,
        file_count: int,
    ) -> BackupValidationResult:
        """
        Validate that the backup contains at least one file.

        Args:
            file_count: Number of files discovered.

        Returns:
            Validation result.
        """
        if file_count <= 0:
            return BackupValidationResult(
                valid=False,
                errors=(
                    "No files were found in the selected "
                    "backup source.",
                ),
            )

        return BackupValidationResult(
            valid=True,
            errors=(),
        )