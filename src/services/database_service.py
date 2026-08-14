"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

SQLite Database Service
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class DatabaseService:
    """Provides SQLite persistence for backup metadata."""

    def __init__(self, database_path: Path) -> None:
        """
        Initialize the database service.

        Args:
            database_path: Path to the SQLite database file.
        """
        self._database_path = database_path

        self._database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize_database()

    def _connect(self) -> sqlite3.Connection:
        """Create a SQLite database connection."""
        connection = sqlite3.connect(
            self._database_path
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize_database(self) -> None:
        """Create the application database tables."""

        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS backups (
                    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_path TEXT NOT NULL,
                    s3_bucket TEXT NOT NULL,
                    s3_prefix TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    total_files INTEGER NOT NULL DEFAULT 0,
                    successful_files INTEGER NOT NULL DEFAULT 0,
                    failed_files INTEGER NOT NULL DEFAULT 0,
                    total_bytes INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL
                )
                """
            )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS backup_files (
                    backup_file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    backup_id INTEGER NOT NULL,
                    local_path TEXT NOT NULL,
                    relative_path TEXT NOT NULL,
                    s3_key TEXT NOT NULL,
                    file_size INTEGER NOT NULL DEFAULT 0,
                    upload_status TEXT NOT NULL,
                    sha256_hash TEXT,
                    version_id TEXT,
                    etag TEXT,
                    timestamp TEXT,
                    FOREIGN KEY (backup_id)
                        REFERENCES backups (backup_id)
                        ON DELETE CASCADE
                )
                """
            )

            connection.commit()

        self._migrate_backup_files_table()

    def _migrate_backup_files_table(self) -> None:
        """
        Add newly introduced columns to the backup_files table.

        This migration preserves existing backup history and only
        adds the SHA-256 column when it does not already exist.
        """
        with self._connect() as connection:
            columns = connection.execute(
                """
                PRAGMA table_info(backup_files)
                """
            ).fetchall()

            column_names = {
                row["name"]
                for row in columns
            }

            if "sha256_hash" not in column_names:
                connection.execute(
                    """
                    ALTER TABLE backup_files
                    ADD COLUMN sha256_hash TEXT
                    """
                )

            connection.commit()

    def create_backup(
        self,
        source_path: str,
        s3_bucket: str,
        s3_prefix: str,
        start_time: str,
        status: str = "RUNNING",
    ) -> int:
        """
        Create a backup record.

        Args:
            source_path: Local backup source.
            s3_bucket: Destination S3 bucket.
            s3_prefix: Destination S3 prefix.
            start_time: Backup start timestamp.
            status: Initial backup status.

        Returns:
            Newly created backup ID.
        """
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO backups (
                    source_path,
                    s3_bucket,
                    s3_prefix,
                    start_time,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    source_path,
                    s3_bucket,
                    s3_prefix,
                    start_time,
                    status,
                ),
            )

            connection.commit()

            return int(cursor.lastrowid)

    def add_backup_file(
        self,
        backup_id: int,
        local_path: str,
        relative_path: str,
        s3_key: str,
        file_size: int,
        upload_status: str,
        sha256_hash: str | None = None,
        version_id: str | None = None,
        etag: str | None = None,
        timestamp: str | None = None,
    ) -> int:
        """
        Add a file-level record to a backup.

        Args:
            backup_id: Parent backup ID.
            local_path: Original local file path.
            relative_path: Path relative to backup source.
            s3_key: S3 object key.
            file_size: File size in bytes.
            upload_status: Upload result status.
            sha256_hash: SHA-256 hash of the local source file.
            version_id: S3 object version ID, when available.
            etag: S3 ETag, when available.
            timestamp: Object timestamp, when available.

        Returns:
            Newly created backup-file ID.
        """
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO backup_files (
                    backup_id,
                    local_path,
                    relative_path,
                    s3_key,
                    file_size,
                    upload_status,
                    sha256_hash,
                    version_id,
                    etag,
                    timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    backup_id,
                    local_path,
                    relative_path,
                    s3_key,
                    file_size,
                    upload_status,
                    sha256_hash,
                    version_id,
                    etag,
                    timestamp,
                ),
            )

            connection.commit()

            return int(cursor.lastrowid)

    def update_backup(
        self,
        backup_id: int,
        end_time: str,
        total_files: int,
        successful_files: int,
        failed_files: int,
        total_bytes: int,
        status: str,
    ) -> None:
        """
        Update the final state of a backup.

        Args:
            backup_id: Backup record identifier.
            end_time: Backup completion timestamp.
            total_files: Number of files processed.
            successful_files: Number of successful uploads.
            failed_files: Number of failed uploads.
            total_bytes: Combined size of processed files.
            status: Final backup status.
        """
        with self._connect() as connection:
            connection.execute(
                """
                UPDATE backups
                SET
                    end_time = ?,
                    total_files = ?,
                    successful_files = ?,
                    failed_files = ?,
                    total_bytes = ?,
                    status = ?
                WHERE backup_id = ?
                """,
                (
                    end_time,
                    total_files,
                    successful_files,
                    failed_files,
                    total_bytes,
                    status,
                    backup_id,
                ),
            )

            connection.commit()

    def get_backup_history(
        self,
    ) -> list[dict[str, Any]]:
        """
        Retrieve backup history.

        Returns:
            List of backup records ordered by newest first.
        """
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    backup_id,
                    source_path,
                    s3_bucket,
                    s3_prefix,
                    start_time,
                    end_time,
                    total_files,
                    successful_files,
                    failed_files,
                    total_bytes,
                    status
                FROM backups
                ORDER BY backup_id DESC
                """
            ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    def get_backup(
        self,
        backup_id: int,
    ) -> dict[str, Any] | None:
        """
        Retrieve one backup record.

        Args:
            backup_id: Backup identifier.

        Returns:
            Backup record or None when not found.
        """
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    backup_id,
                    source_path,
                    s3_bucket,
                    s3_prefix,
                    start_time,
                    end_time,
                    total_files,
                    successful_files,
                    failed_files,
                    total_bytes,
                    status
                FROM backups
                WHERE backup_id = ?
                """,
                (backup_id,),
            ).fetchone()

        if row is None:
            return None

        return dict(row)

    def get_backup_files(
        self,
        backup_id: int,
    ) -> list[dict[str, Any]]:
        """
        Retrieve file records belonging to a backup.

        Args:
            backup_id: Backup identifier.

        Returns:
            List of file-level backup records.
        """
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    backup_file_id,
                    backup_id,
                    local_path,
                    relative_path,
                    s3_key,
                    file_size,
                    upload_status,
                    sha256_hash,
                    version_id,
                    etag,
                    timestamp
                FROM backup_files
                WHERE backup_id = ?
                ORDER BY backup_file_id
                """,
                (backup_id,),
            ).fetchall()

        return [
            dict(row)
            for row in rows
        ]