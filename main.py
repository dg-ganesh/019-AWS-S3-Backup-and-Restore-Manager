"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Application Entry Point
"""

from __future__ import annotations

import tkinter as tk

from src.config import get_config

from src.core.backup.backup_engine import BackupEngine
from src.core.backup.backup_validator import BackupValidator

from src.core.history.backup_history import BackupHistory

from src.core.restore.restore_engine import RestoreEngine
from src.core.restore.restore_history import RestoreHistory
from src.core.restore.restore_validator import RestoreValidator

from src.services.database_service import DatabaseService
from src.services.file_service import FileService
from src.services.logging_service import LoggingService
from src.services.s3_restore_service import S3RestoreService
from src.services.s3_service import S3Service

from src.ui.main_window import MainWindow


def main() -> None:
    """Initialize and start the application."""
    config = get_config()

    logging_service = LoggingService(
        log_directory=config.logs_directory,
        application_version=config.app_version,
    )

    logging_service.start_execution()

    try:
        logging_service.record_checkpoint(
            "Application configuration loaded"
        )

        s3_service = S3Service(
            region_name=config.aws_region
        )

        logging_service.record_checkpoint(
            "S3 service initialized"
        )

        database_service = DatabaseService(
            database_path=config.database_path
        )

        logging_service.record_checkpoint(
            "SQLite database initialized"
        )

        file_service = FileService()

        backup_validator = BackupValidator()

        backup_engine = BackupEngine(
            file_service=file_service,
            s3_service=s3_service,
            database_service=database_service,
            backup_validator=backup_validator,
        )

        backup_history = BackupHistory(
            database_service=database_service
        )

        logging_service.record_checkpoint(
            "Backup services initialized"
        )

        # -------------------------------------------------
        # Restore services
        # -------------------------------------------------

        s3_restore_service = S3RestoreService(
            region_name=config.aws_region
        )

        restore_history = RestoreHistory(
            database_service=database_service
        )

        restore_validator = RestoreValidator()

        restore_engine = RestoreEngine(
            s3_restore_service=s3_restore_service,
            restore_history=restore_history,
            restore_validator=restore_validator,
        )

        logging_service.record_checkpoint(
            "Restore services initialized"
        )

        # -------------------------------------------------
        # Application window
        # -------------------------------------------------

        root = tk.Tk()

        MainWindow(
            root=root,
            config=config,
            s3_service=s3_service,
            logging_service=logging_service,
            database_service=database_service,
            backup_engine=backup_engine,
            backup_history=backup_history,
            restore_engine=restore_engine,
            restore_history=restore_history,
        )

        logging_service.record_checkpoint(
            "Main application window initialized"
        )

        logging_service.complete_execution(
            success=True
        )

        root.mainloop()

    except Exception as exc:
        logging_service.record_error(
            f"Application startup failed: {exc}"
        )

        logging_service.complete_execution(
            success=False
        )

        raise


if __name__ == "__main__":
    main()