"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore History
"""

from __future__ import annotations

from typing import Any

from src.services.database_service import DatabaseService


class RestoreHistory:
    """Provides backup metadata required by the restore workflow."""

    def __init__(
        self,
        database_service: DatabaseService,
    ) -> None:
        """
        Initialize the restore history service.

        Args:
            database_service: SQLite persistence service.
        """
        self._database_service = database_service

    def get_backup(
        self,
        backup_id: int,
    ) -> dict[str, Any] | None:
        """
        Retrieve a backup record.

        Args:
            backup_id: Backup identifier.

        Returns:
            Backup record, or None if it does not exist.
        """
        if backup_id <= 0:
            return None

        return self._database_service.get_backup(
            backup_id
        )

    def get_backup_files(
        self,
        backup_id: int,
    ) -> list[dict[str, Any]]:
        """
        Retrieve the files associated with a backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            Backup-file records.
        """
        if backup_id <= 0:
            return []

        return self._database_service.get_backup_files(
            backup_id
        )

    def get_restore_source(
        self,
        backup_id: int,
    ) -> dict[str, Any] | None:
        """
        Build the source information required for restoration.

        Args:
            backup_id: Backup identifier.

        Returns:
            Dictionary containing backup metadata and files,
            or None if the backup does not exist.
        """
        backup = self.get_backup(
            backup_id
        )

        if backup is None:
            return None

        files = self.get_backup_files(
            backup_id
        )

        return {
            "backup_id": backup["backup_id"],
            "source_path": backup["source_path"],
            "s3_bucket": backup["s3_bucket"],
            "s3_prefix": backup["s3_prefix"],
            "start_time": backup["start_time"],
            "end_time": backup["end_time"],
            "total_files": backup["total_files"],
            "successful_files": backup["successful_files"],
            "failed_files": backup["failed_files"],
            "total_bytes": backup["total_bytes"],
            "status": backup["status"],
            "files": files,
        }

    def get_completed_backups(
        self,
    ) -> list[dict[str, Any]]:
        """
        Retrieve backups suitable for restoration.

        Only fully completed backups are returned.

        Returns:
            Completed backup records.
        """
        backups = (
            self._database_service.get_backup_history()
        )

        return [
            backup
            for backup in backups
            if backup["status"] == "COMPLETED"
        ]

    def is_restorable(
        self,
        backup_id: int,
    ) -> bool:
        """
        Determine whether a backup can be restored.

        A backup is restorable when:
        - It exists.
        - It completed successfully.
        - It contains at least one file.

        Args:
            backup_id: Backup identifier.

        Returns:
            True when the backup is suitable for restoration.
        """
        source = self.get_restore_source(
            backup_id
        )

        if source is None:
            return False

        if source["status"] != "COMPLETED":
            return False

        return len(source["files"]) > 0