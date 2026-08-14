"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup History Manager
"""

from __future__ import annotations

from typing import Any

from src.services.database_service import DatabaseService


class BackupHistory:
    """Provides business-level access to backup history."""

    def __init__(
        self,
        database_service: DatabaseService,
    ) -> None:
        """
        Initialize the backup history service.

        Args:
            database_service: SQLite persistence service.
        """
        self._database_service = database_service

    def get_all_backups(self) -> list[dict[str, Any]]:
        """
        Return all recorded backups.

        Returns:
            Backup records ordered newest first.
        """
        return self._database_service.get_backup_history()

    def get_backup(
        self,
        backup_id: int,
    ) -> dict[str, Any] | None:
        """
        Retrieve a specific backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            Backup record or None when not found.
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
        Retrieve all files belonging to a backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            File-level records belonging to the backup.
        """
        if backup_id <= 0:
            return []

        return self._database_service.get_backup_files(
            backup_id
        )

    def get_backup_summary(
        self,
        backup_id: int,
    ) -> dict[str, Any] | None:
        """
        Build a summary of a specific backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            Summary dictionary or None when backup is not found.
        """
        backup = self.get_backup(backup_id)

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
            "file_records": files,
        }

    def get_successful_backups(
        self,
    ) -> list[dict[str, Any]]:
        """
        Return backups that completed successfully.

        Returns:
            Successful backup records.
        """
        backups = self.get_all_backups()

        return [
            backup
            for backup in backups
            if backup["status"] == "COMPLETED"
        ]

    def get_failed_or_partial_backups(
        self,
    ) -> list[dict[str, Any]]:
        """
        Return backups that contain failures.

        Returns:
            Failed or partially successful backups.
        """
        backups = self.get_all_backups()

        return [
            backup
            for backup in backups
            if backup["status"]
            in {
                "FAILED",
                "COMPLETED_WITH_ERRORS",
            }
        ]