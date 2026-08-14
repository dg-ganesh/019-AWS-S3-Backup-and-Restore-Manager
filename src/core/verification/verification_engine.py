"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Verification Engine
"""

from __future__ import annotations

from datetime import datetime

from src.core.history.backup_history import BackupHistory
from src.models.verification_model import (
    VerificationFileResult,
    VerificationModel,
)
from src.services.s3_verification_service import (
    S3VerificationService,
)


class VerificationEngine:
    """Coordinates verification of recorded S3 backups."""

    def __init__(
        self,
        backup_history: BackupHistory,
        s3_verification_service: S3VerificationService,
    ) -> None:
        """
        Initialize the verification engine.

        Args:
            backup_history:
                Service used to retrieve backup records.
            s3_verification_service:
                Service used to verify S3 objects.
        """
        self._backup_history = backup_history
        self._s3_verification_service = (
            s3_verification_service
        )

    def verify_backup(
        self,
        backup_id: int,
    ) -> VerificationModel:
        """
        Verify all S3 objects belonging to a backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            VerificationModel containing the complete
            verification result.

        Raises:
            ValueError: If the backup does not exist.
        """
        backup = self._backup_history.get_backup(
            backup_id
        )

        if backup is None:
            raise ValueError(
                f"Backup #{backup_id} does not exist."
            )

        backup_files = (
            self._backup_history.get_backup_files(
                backup_id
            )
        )

        verification = VerificationModel(
            backup_id=backup_id,
            bucket=backup["s3_bucket"],
            prefix=backup["s3_prefix"],
        )

        verification.mark_started()

        for backup_file in backup_files:
            result = (
                self._s3_verification_service
                .verify_object(
                    bucket_name=backup[
                        "s3_bucket"
                    ],
                    object_key=backup_file[
                        "s3_key"
                    ],
                    expected_size=backup_file[
                        "file_size"
                    ],
                    expected_etag=backup_file[
                        "etag"
                    ],
                    expected_version_id=(
                        backup_file[
                            "version_id"
                        ]
                    ),
                )
            )

            file_result = (
                VerificationFileResult(
                    relative_path=backup_file[
                        "relative_path"
                    ],
                    s3_key=backup_file[
                        "s3_key"
                    ],
                    expected_size=(
                        backup_file[
                            "file_size"
                        ]
                    ),
                    actual_size=result.actual_size,
                    expected_etag=(
                        backup_file[
                            "etag"
                        ]
                    ),
                    actual_etag=result.actual_etag,
                    expected_version_id=(
                        backup_file[
                            "version_id"
                        ]
                    ),
                    actual_version_id=(
                        result.actual_version_id
                    ),
                    status=result.status,
                    message=result.message,
                    verified_at=datetime.now(),
                )
            )

            verification.add_file_result(
                file_result
            )

        verification.mark_completed(
            end_time=datetime.now()
        )

        return verification