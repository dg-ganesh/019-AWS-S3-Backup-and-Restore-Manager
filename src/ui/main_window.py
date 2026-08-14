"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Main Application Window
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.config import AppConfig

from src.core.backup.backup_engine import BackupEngine
from src.core.history.backup_history import BackupHistory

from src.core.restore.restore_engine import RestoreEngine
from src.core.restore.restore_history import RestoreHistory

from src.models.backup_model import BackupModel
from src.models.restore_model import RestoreModel

from src.services.database_service import DatabaseService
from src.services.logging_service import LoggingService
from src.services.s3_service import S3Service

from src.ui.backup_panel import BackupPanel
from src.ui.history_panel import HistoryPanel
from src.ui.restore_panel import RestorePanel
from src.ui.settings_panel import SettingsPanel


class MainWindow(ttk.Frame):
    """Main application window and UI coordinator."""

    def __init__(
        self,
        root: tk.Tk,
        config: AppConfig,
        s3_service: S3Service,
        logging_service: LoggingService,
        database_service: DatabaseService,
        backup_engine: BackupEngine,
        backup_history: BackupHistory,
        restore_engine: RestoreEngine,
        restore_history: RestoreHistory,
    ) -> None:
        """
        Initialize the main application window.

        Args:
            root: Root Tkinter window.
            config: Application configuration.
            s3_service: Amazon S3 service.
            logging_service: Application logging service.
            database_service: SQLite database service.
            backup_engine: Backup workflow engine.
            backup_history: Backup history service.
            restore_engine: Restore workflow engine.
            restore_history: Restore history service.
        """
        super().__init__(
            root,
            padding=12,
        )

        self._root = root
        self._config = config
        self._s3_service = s3_service
        self._logging_service = logging_service
        self._database_service = database_service
        self._backup_engine = backup_engine
        self._backup_history = backup_history
        self._restore_engine = restore_engine
        self._restore_history = restore_history

        self._configure_root()
        self._build_widgets()

    def _configure_root(self) -> None:
        """Configure the main application window."""
        self._root.title(
            self._config.app_name
        )

        self._root.geometry(
            "1100x700"
        )

        self._root.minsize(
            900,
            600,
        )

        self._root.columnconfigure(
            0,
            weight=1,
        )

        self._root.rowconfigure(
            0,
            weight=1,
        )

    def _build_widgets(self) -> None:
        """Build the main application layout."""
        self.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.columnconfigure(
            0,
            weight=1,
        )

        self.rowconfigure(
            1,
            weight=1,
        )

        self._build_header()
        self._build_notebook()
        self._build_footer()

    def _build_header(self) -> None:
        """Build the application header."""
        header_frame = ttk.Frame(self)

        header_frame.grid(
            row=0,
            column=0,
            sticky="ew",
        )

        header_frame.columnconfigure(
            0,
            weight=1,
        )

        ttk.Label(
            header_frame,
            text=self._config.app_name,
            font=("Segoe UI", 16, "bold"),
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        ttk.Label(
            header_frame,
            text=(
                f"Version "
                f"{self._config.app_version}"
            ),
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(2, 0),
        )

    def _build_notebook(self) -> None:
        """Build the main application tabs."""
        notebook = ttk.Notebook(self)

        notebook.grid(
            row=1,
            column=0,
            sticky="nsew",
            pady=(12, 0),
        )

        settings_frame = ttk.Frame(
            notebook
        )

        backup_frame = ttk.Frame(
            notebook
        )

        restore_frame = ttk.Frame(
            notebook
        )

        history_frame = ttk.Frame(
            notebook
        )

        notebook.add(
            settings_frame,
            text="Settings",
        )

        notebook.add(
            backup_frame,
            text="Backup",
        )

        notebook.add(
            restore_frame,
            text="Restore",
        )

        notebook.add(
            history_frame,
            text="History",
        )

        # -------------------------------------------------
        # Settings
        # -------------------------------------------------

        self._settings_panel = SettingsPanel(
            settings_frame,
            s3_service=self._s3_service,
            logging_service=self._logging_service,
            default_region=self._config.aws_region,
            default_bucket=self._config.s3_bucket,
            default_prefix=self._config.s3_prefix,
        )

        self._settings_panel.pack(
            fill="both",
            expand=True,
        )

        # -------------------------------------------------
        # Backup
        # -------------------------------------------------

        self._backup_panel = BackupPanel(
            backup_frame,
            backup_engine=self._backup_engine,
            default_bucket=self._config.s3_bucket,
            default_prefix=self._config.s3_prefix,
            on_backup_completed=(
                self._handle_backup_completed
            ),
        )

        self._backup_panel.pack(
            fill="both",
            expand=True,
        )

        # -------------------------------------------------
        # Restore
        # -------------------------------------------------

        self._restore_panel = RestorePanel(
            restore_frame,
            restore_engine=self._restore_engine,
            restore_history=self._restore_history,
            on_restore_completed=(
                self._handle_restore_completed
            ),
        )

        self._restore_panel.pack(
            fill="both",
            expand=True,
        )

        # -------------------------------------------------
        # History
        # -------------------------------------------------

        self._history_panel = HistoryPanel(
            history_frame,
            backup_history=self._backup_history,
        )

        self._history_panel.pack(
            fill="both",
            expand=True,
        )

    def _build_footer(self) -> None:
        """Build the application footer."""
        footer_frame = ttk.Frame(self)

        footer_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(12, 0),
        )

        ttk.Label(
            footer_frame,
            text=(
                "Amazon S3 Backup & Restore Manager"
            ),
        ).pack(
            side="left",
        )

    def _handle_backup_completed(
        self,
        _backup: BackupModel,
    ) -> None:
        """Refresh history and restore lists after backup."""
        self._history_panel.refresh()
        self._restore_panel.refresh()

    def _handle_restore_completed(
        self,
        _restore: RestoreModel,
    ) -> None:
        """Handle successful restore completion."""
        self._logging_service.record_checkpoint(
            "Restore operation completed"
        )

    def get_s3_configuration(
        self,
    ) -> dict[str, str]:
        """
        Return current S3 configuration.

        Returns:
            Dictionary containing region, bucket, and prefix.
        """
        return (
            self._settings_panel
            .get_configuration()
        )