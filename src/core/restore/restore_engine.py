"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore Engine
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from src.core.restore.restore_history import RestoreHistory
from src.core.restore.restore_validator import RestoreValidator
from src.models.restore_model import (
    RestoreFileResult,
    RestoreModel,
)
from src.services.file_integrity_service import (
    FileIntegrityService,
)
from src.services.restore_verification_service import (
    RestoreVerificationService,
)
from src.services.s3_restore_service import S3RestoreService


class RestoreEngine:
    """Coordinates restoration and integrity verification."""

    def __init__(
        self,
        s3_restore_service: S3RestoreService,
        restore_history: RestoreHistory,
        restore_validator: RestoreValidator,
    ) -> None:
        """
        Initialize the restore engine.

        Args:
            s3_restore_service: S3 download service.
            restore_history: Backup metadata service.
            restore_validator: Restore request validator.
        """
        self._s3_restore_service = s3_restore_service
        self._restore_history = restore_history
        self._restore_validator = restore_validator

        self._file_integrity_service = (
            FileIntegrityService()
        )

        self._restore_verification_service = (
            RestoreVerificationService(
                file_integrity_service=(
                    self._file_integrity_service
                )
            )
        )

    def execute(
        self,
        backup_id: int,
        destination_path: str | Path,
    ) -> RestoreModel:
        """
        Restore a completed backup and verify restored files.

        Args:
            backup_id: ID of the backup to restore.
            destination_path: Local restore destination.

        Returns:
            Completed RestoreModel.

        Raises:
            ValueError: If the restore request is invalid.
            RuntimeError: If the backup cannot be restored.
        """
        source = self._restore_history.get_restore_source(
            backup_id
        )

        if source is None:
            raise ValueError(
                f"Backup #{backup_id} does not exist."
            )

        validation = self._restore_validator.validate(
            backup_id=backup_id,
            s3_bucket=source["s3_bucket"],
            s3_prefix=source["s3_prefix"],
            destination_path=destination_path,
        )

        if not validation.valid:
            raise ValueError(
                validation.message
            )

        files = source["files"]

        file_validation = (
            self._restore_validator.validate_backup_files(
                len(files)
            )
        )

        if not file_validation.valid:
            raise RuntimeError(
                file_validation.message
            )

        if source["status"] != "COMPLETED":
            raise RuntimeError(
                (
                    f"Backup #{backup_id} cannot be restored "
                    f"because its status is "
                    f"'{source['status']}'."
                )
            )

        destination = (
            Path(destination_path)
            .expanduser()
            .resolve()
        )

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        restore = RestoreModel(
            backup_id=backup_id,
            source_bucket=source["s3_bucket"],
            source_prefix=source["s3_prefix"],
            destination_path=str(destination),
        )

        restore.mark_started()

        successful_files = 0
        failed_files = 0
        total_bytes = 0

        for backup_file in files:
            local_destination = (
                destination
                / Path(
                    backup_file["relative_path"]
                )
            )

            download_result = (
                self._s3_restore_service.download_file(
                    bucket_name=source["s3_bucket"],
                    object_key=backup_file["s3_key"],
                    destination_path=local_destination,
                    version_id=backup_file["version_id"],
                )
            )

            if not download_result.success:
                failed_files += 1

                restore.add_verification_result(
                    RestoreFileResult(
                        relative_path=(
                            backup_file[
                                "relative_path"
                            ]
                        ),
                        local_path=str(
                            local_destination
                        ),
                        status="FAILED",
                        message=(
                            download_result.message
                        ),
                        expected_size=(
                            backup_file[
                                "file_size"
                            ]
                        ),
                        expected_sha256=(
                            backup_file.get(
                                "sha256_hash"
                            )
                        ),
                        verified=False,
                    )
                )

                continue

            verification_result = (
                self._restore_verification_service.verify_file(
                    local_path=local_destination,
                    relative_path=(
                        backup_file[
                            "relative_path"
                        ]
                    ),
                    expected_size=(
                        backup_file[
                            "file_size"
                        ]
                    ),
                    expected_sha256=(
                        backup_file.get(
                            "sha256_hash"
                        )
                    ),
                )
            )

            restore.add_verification_result(
                RestoreFileResult(
                    relative_path=(
                        verification_result.relative_path
                    ),
                    local_path=(
                        verification_result.local_path
                        or str(local_destination)
                    ),
                    status=(
                        verification_result.status
                    ),
                    message=(
                        verification_result.message
                    ),
                    expected_size=(
                        verification_result.expected_size
                    ),
                    actual_size=(
                        verification_result.actual_size
                    ),
                    expected_sha256=(
                        verification_result.expected_sha256
                    ),
                    actual_sha256=(
                        verification_result.actual_sha256
                    ),
                    verified=(
                        verification_result.success
                    ),
                )
            )

            if verification_result.success:
                successful_files += 1

                total_bytes += backup_file[
                    "file_size"
                ]

                restore.add_restored_file(
                    str(local_destination)
                )

            else:
                failed_files += 1

        restore.mark_completed(
            total_files=len(files),
            successful_files=successful_files,
            failed_files=failed_files,
            total_bytes=total_bytes,
            end_time=datetime.now(),
        )

        return restore