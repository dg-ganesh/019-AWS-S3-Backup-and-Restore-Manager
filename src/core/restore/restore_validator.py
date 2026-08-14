"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore Validator
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RestoreValidationResult:
    """Result of restore-request validation."""

    valid: bool
    message: str


class RestoreValidator:
    """Validates restore requests before execution."""

    def validate(
        self,
        backup_id: int,
        s3_bucket: str,
        s3_prefix: str,
        destination_path: str | Path,
    ) -> RestoreValidationResult:
        """
        Validate a restore request.

        Args:
            backup_id: ID of the backup to restore.
            s3_bucket: Source S3 bucket.
            s3_prefix: Source S3 prefix.
            destination_path: Local restore destination.

        Returns:
            RestoreValidationResult.
        """
        if backup_id <= 0:
            return RestoreValidationResult(
                valid=False,
                message="Backup ID must be greater than zero.",
            )

        if not s3_bucket.strip():
            return RestoreValidationResult(
                valid=False,
                message="S3 bucket name cannot be empty.",
            )

        if not s3_prefix.strip():
            return RestoreValidationResult(
                valid=False,
                message="S3 prefix cannot be empty.",
            )

        if not str(destination_path).strip():
            return RestoreValidationResult(
                valid=False,
                message="Restore destination cannot be empty.",
            )

        destination = (
            Path(destination_path)
            .expanduser()
            .resolve()
        )

        if destination.exists() and destination.is_file():
            return RestoreValidationResult(
                valid=False,
                message=(
                    "Restore destination cannot be "
                    "an existing file."
                ),
            )

        return RestoreValidationResult(
            valid=True,
            message="Restore request is valid.",
        )

    def validate_backup_files(
        self,
        file_count: int,
    ) -> RestoreValidationResult:
        """
        Validate that a backup contains files.

        Args:
            file_count: Number of files associated with the backup.

        Returns:
            RestoreValidationResult.
        """
        if file_count <= 0:
            return RestoreValidationResult(
                valid=False,
                message=(
                    "The selected backup contains "
                    "no files to restore."
                ),
            )

        return RestoreValidationResult(
            valid=True,
            message="Backup contains files available for restore.",
        )

    def validate_destination(
        self,
        destination_path: str | Path,
    ) -> RestoreValidationResult:
        """
        Validate the local restore destination.

        The destination may already exist as a directory.
        A new directory can also be created by the restore engine.

        Args:
            destination_path: Local restore destination.

        Returns:
            RestoreValidationResult.
        """
        if not str(destination_path).strip():
            return RestoreValidationResult(
                valid=False,
                message="Restore destination cannot be empty.",
            )

        destination = (
            Path(destination_path)
            .expanduser()
            .resolve()
        )

        if destination.exists() and destination.is_file():
            return RestoreValidationResult(
                valid=False,
                message=(
                    "Restore destination must be "
                    "a directory."
                ),
            )

        return RestoreValidationResult(
            valid=True,
            message="Restore destination is valid.",
        )