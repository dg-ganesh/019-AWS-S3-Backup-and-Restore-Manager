"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup Engine
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from src.core.backup.backup_validator import BackupValidator
from src.models.backup_file_model import BackupFileModel
from src.models.backup_model import BackupModel
from src.services.database_service import DatabaseService
from src.services.file_integrity_service import (
    FileIntegrityService,
)
from src.services.file_service import FileMetadata, FileService
from src.services.s3_service import S3Service


class BackupEngine:
    """Coordinates the complete local-to-S3 backup workflow."""

    def __init__(
        self,
        file_service: FileService,
        s3_service: S3Service,
        database_service: DatabaseService,
        backup_validator: BackupValidator,
    ) -> None:
        """
        Initialize the backup engine.

        Args:
            file_service: Local filesystem service.
            s3_service: Amazon S3 service.
            database_service: SQLite persistence service.
            backup_validator: Backup request validator.
        """
        self._file_service = file_service
        self._s3_service = s3_service
        self._database_service = database_service
        self._backup_validator = backup_validator

        self._file_integrity_service = (
            FileIntegrityService()
        )

    def execute(
        self,
        source_path: str | Path,
        s3_bucket: str,
        s3_prefix: str,
    ) -> BackupModel:
        """
        Execute a complete backup operation.

        Args:
            source_path: Local file or directory to back up.
            s3_bucket: Destination S3 bucket.
            s3_prefix: Destination S3 prefix.

        Returns:
            Completed BackupModel.

        Raises:
            ValueError: If the backup request is invalid.
            RuntimeError: If no files can be processed.
        """
        validation = self._backup_validator.validate(
            source_path=source_path,
            s3_bucket=s3_bucket,
            s3_prefix=s3_prefix,
        )

        if not validation.valid:
            raise ValueError(validation.message)

        source = self._file_service.validate_source(
            source_path
        )

        file_metadata = self._file_service.collect_metadata(
            source
        )

        file_validation = (
            self._backup_validator.validate_file_count(
                len(file_metadata)
            )
        )

        if not file_validation.valid:
            raise RuntimeError(
                file_validation.message
            )

        start_time = datetime.now()

        backup_id = self._database_service.create_backup(
            source_path=str(source),
            s3_bucket=s3_bucket.strip(),
            s3_prefix=s3_prefix.strip(),
            start_time=start_time.isoformat(
                timespec="seconds"
            ),
        )

        backup = BackupModel(
            backup_id=backup_id,
            source_path=str(source),
            s3_bucket=s3_bucket.strip(),
            s3_prefix=s3_prefix.strip(),
            start_time=start_time,
        )

        total_files = len(file_metadata)
        successful_files = 0
        failed_files = 0
        total_bytes = 0

        backup_prefix = self._build_backup_prefix(
            s3_prefix=s3_prefix,
            backup_id=backup_id,
        )

        for metadata in file_metadata:
            total_bytes += metadata.size_bytes

            backup_file = self._create_backup_file(
                backup_id=backup_id,
                metadata=metadata,
                s3_key=self._build_s3_key(
                    backup_prefix,
                    metadata.relative_path,
                ),
            )

            try:
                backup_file.sha256_hash = (
                    self._file_integrity_service
                    .calculate_sha256(
                        metadata.path
                    )
                )

                result = self._s3_service.upload_file(
                    bucket_name=s3_bucket.strip(),
                    file_path=metadata.path,
                    object_key=backup_file.s3_key,
                )

                if result.success:
                    backup_file.mark_success(
                        version_id=result.version_id,
                        etag=result.etag,
                        timestamp=datetime.now(),
                    )

                    successful_files += 1

                else:
                    backup_file.mark_failed()
                    failed_files += 1

            except Exception:
                backup_file.mark_failed()
                failed_files += 1

            self._database_service.add_backup_file(
                backup_id=backup_file.backup_id,
                local_path=backup_file.local_path,
                relative_path=backup_file.relative_path,
                s3_key=backup_file.s3_key,
                file_size=backup_file.file_size,
                upload_status=backup_file.upload_status,
                sha256_hash=backup_file.sha256_hash,
                version_id=backup_file.version_id,
                etag=backup_file.etag,
                timestamp=(
                    backup_file.timestamp.isoformat()
                    if backup_file.timestamp
                    else None
                ),
            )

        end_time = datetime.now()

        backup.mark_completed(
            total_files=total_files,
            successful_files=successful_files,
            failed_files=failed_files,
            total_bytes=total_bytes,
            end_time=end_time,
        )

        self._database_service.update_backup(
            backup_id=backup_id,
            end_time=end_time.isoformat(
                timespec="seconds"
            ),
            total_files=backup.total_files,
            successful_files=backup.successful_files,
            failed_files=backup.failed_files,
            total_bytes=backup.total_bytes,
            status=backup.status,
        )

        return backup

    def _create_backup_file(
        self,
        backup_id: int,
        metadata: FileMetadata,
        s3_key: str,
    ) -> BackupFileModel:
        """Create a backup-file model from local metadata."""
        return BackupFileModel(
            backup_file_id=None,
            backup_id=backup_id,
            local_path=str(metadata.path),
            relative_path=metadata.relative_path,
            s3_key=s3_key,
            file_size=metadata.size_bytes,
        )

    def _build_backup_prefix(
        self,
        s3_prefix: str,
        backup_id: int,
    ) -> str:
        """Build the S3 prefix for a logical backup."""
        prefix = s3_prefix.strip().strip("/")

        return (
            f"{prefix}/"
            f"backup-{backup_id}"
        )

    def _build_s3_key(
        self,
        backup_prefix: str,
        relative_path: str,
    ) -> str:
        """Build the final S3 object key."""
        clean_relative_path = (
            relative_path
            .replace("\\", "/")
            .lstrip("/")
        )

        return (
            f"{backup_prefix}/"
            f"{clean_relative_path}"
        )