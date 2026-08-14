"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup Panel
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from threading import Thread
from typing import Callable

from src.core.backup.backup_engine import BackupEngine
from src.models.backup_model import BackupModel


class BackupPanel(ttk.Frame):
    """Provides the user interface for creating backups."""

    def __init__(
        self,
        parent: tk.Misc,
        backup_engine: BackupEngine,
        default_bucket: str = "",
        default_prefix: str = "backups/",
        on_backup_completed: Callable[
            [BackupModel],
            None,
        ]
        | None = None,
    ) -> None:
        """
        Initialize the backup panel.

        Args:
            parent: Parent Tkinter widget.
            backup_engine: Backup workflow engine.
            default_bucket: Initial S3 bucket.
            default_prefix: Initial S3 prefix.
            on_backup_completed: Optional callback after backup.
        """
        super().__init__(parent, padding=12)

        self._backup_engine = backup_engine
        self._on_backup_completed = on_backup_completed

        self._source_var = tk.StringVar()
        self._bucket_var = tk.StringVar(
            value=default_bucket
        )
        self._prefix_var = tk.StringVar(
            value=default_prefix
        )
        self._status_var = tk.StringVar(
            value="Ready to create a backup."
        )

        self._backup_button: ttk.Button | None = None

        self._build_widgets()

    def _build_widgets(self) -> None:
        """Build the backup panel controls."""
        self.columnconfigure(
            1,
            weight=1,
        )

        ttk.Label(
            self,
            text="Create Backup",
            font=("Segoe UI", 12, "bold"),
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(0, 12),
        )

        ttk.Label(
            self,
            text="Source:",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        ttk.Entry(
            self,
            textvariable=self._source_var,
        ).grid(
            row=1,
            column=1,
            columnspan=3,
            sticky="ew",
            pady=5,
        )

        ttk.Button(
            self,
            text="Browse File",
            command=self._browse_file,
        ).grid(
            row=2,
            column=1,
            sticky="w",
            pady=5,
        )

        ttk.Button(
            self,
            text="Browse Folder",
            command=self._browse_folder,
        ).grid(
            row=2,
            column=2,
            sticky="w",
            padx=(8, 0),
            pady=5,
        )

        ttk.Label(
            self,
            text="S3 Bucket:",
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        ttk.Entry(
            self,
            textvariable=self._bucket_var,
        ).grid(
            row=3,
            column=1,
            columnspan=3,
            sticky="ew",
            pady=5,
        )

        ttk.Label(
            self,
            text="S3 Prefix:",
        ).grid(
            row=4,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        ttk.Entry(
            self,
            textvariable=self._prefix_var,
        ).grid(
            row=4,
            column=1,
            columnspan=3,
            sticky="ew",
            pady=5,
        )

        self._backup_button = ttk.Button(
            self,
            text="Start Backup",
            command=self._start_backup,
        )

        self._backup_button.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(15, 8),
        )

        ttk.Label(
            self,
            textvariable=self._status_var,
            wraplength=700,
        ).grid(
            row=6,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(5, 0),
        )

    def _browse_file(self) -> None:
        """Allow the user to select a single file."""
        selected_file = filedialog.askopenfilename(
            title="Select File to Back Up"
        )

        if selected_file:
            self._source_var.set(
                selected_file
            )

    def _browse_folder(self) -> None:
        """Allow the user to select a complete folder."""
        selected_directory = filedialog.askdirectory(
            title="Select Folder to Back Up"
        )

        if selected_directory:
            self._source_var.set(
                selected_directory
            )

    def _start_backup(self) -> None:
        """Validate inputs and start the backup operation."""
        source = self._source_var.get().strip()
        bucket = self._bucket_var.get().strip()
        prefix = self._prefix_var.get().strip()

        if not source:
            messagebox.showerror(
                "Backup Error",
                "Please select a file or folder to back up.",
            )
            return

        if not Path(source).expanduser().exists():
            messagebox.showerror(
                "Backup Error",
                "The selected backup source does not exist.",
            )
            return

        if not bucket:
            messagebox.showerror(
                "Backup Error",
                "S3 bucket name is required.",
            )
            return

        if not prefix:
            messagebox.showerror(
                "Backup Error",
                "S3 prefix is required.",
            )
            return

        self._set_backup_running()

        thread = Thread(
            target=self._execute_backup,
            args=(source, bucket, prefix),
            daemon=True,
        )

        thread.start()

    def _execute_backup(
        self,
        source: str,
        bucket: str,
        prefix: str,
    ) -> None:
        """Execute the backup engine in a worker thread."""
        try:
            backup = self._backup_engine.execute(
                source_path=source,
                s3_bucket=bucket,
                s3_prefix=prefix,
            )

            self.after(
                0,
                self._handle_backup_completed,
                backup,
            )

        except Exception as exc:
            self.after(
                0,
                self._handle_backup_failed,
                str(exc),
            )

    def _handle_backup_completed(
        self,
        backup: BackupModel,
    ) -> None:
        """Handle a completed backup on the UI thread."""
        self._set_backup_ready()

        duration = backup.duration_seconds

        duration_text = (
            f"{duration:.2f} seconds"
            if duration is not None
            else "Unknown"
        )

        self._status_var.set(
            f"Backup #{backup.backup_id} "
            f"completed with status "
            f"{backup.status}. "
            f"Files: {backup.successful_files}/"
            f"{backup.total_files}. "
            f"Duration: {duration_text}."
        )

        if self._on_backup_completed is not None:
            self._on_backup_completed(
                backup
            )

        if backup.status == "COMPLETED":
            messagebox.showinfo(
                "Backup Complete",
                (
                    f"Backup #{backup.backup_id} "
                    f"completed successfully.\n\n"
                    f"Files: {backup.successful_files}\n"
                    f"Total size: "
                    f"{backup.total_bytes:,} bytes"
                ),
            )
        else:
            messagebox.showwarning(
                "Backup Completed With Errors",
                (
                    f"Backup #{backup.backup_id} "
                    f"finished with status "
                    f"{backup.status}.\n\n"
                    f"Successful files: "
                    f"{backup.successful_files}\n"
                    f"Failed files: "
                    f"{backup.failed_files}"
                ),
            )

    def _handle_backup_failed(
        self,
        error_message: str,
    ) -> None:
        """Handle a backup exception on the UI thread."""
        self._set_backup_ready()

        self._status_var.set(
            "Backup failed."
        )

        messagebox.showerror(
            "Backup Failed",
            error_message,
        )

    def _set_backup_running(self) -> None:
        """Disable backup initiation while a backup is running."""
        self._status_var.set(
            "Backup is running..."
        )

        if self._backup_button is not None:
            self._backup_button.configure(
                state="disabled"
            )

    def _set_backup_ready(self) -> None:
        """Re-enable backup initiation."""
        if self._backup_button is not None:
            self._backup_button.configure(
                state="normal"
            )

    def get_configuration(self) -> dict[str, str]:
        """
        Return the current backup configuration.

        Returns:
            Dictionary containing source, bucket, and prefix.
        """
        return {
            "source": self._source_var.get().strip(),
            "bucket": self._bucket_var.get().strip(),
            "prefix": self._prefix_var.get().strip(),
        }