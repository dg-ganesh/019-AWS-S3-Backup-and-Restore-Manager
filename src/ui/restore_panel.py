"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore Panel
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from threading import Thread
from tkinter import filedialog, messagebox, ttk
from typing import Any, Callable

from src.core.restore.restore_engine import RestoreEngine
from src.core.restore.restore_history import RestoreHistory
from src.models.restore_model import RestoreModel


class RestorePanel(ttk.Frame):
    """Provides the user interface for restoring backups."""

    def __init__(
        self,
        parent: tk.Misc,
        restore_engine: RestoreEngine,
        restore_history: RestoreHistory,
        on_restore_completed: Callable[
            [RestoreModel],
            None,
        ]
        | None = None,
    ) -> None:
        """
        Initialize the restore panel.

        Args:
            parent: Parent Tkinter widget.
            restore_engine: Restore workflow engine.
            restore_history: Restore history service.
            on_restore_completed: Optional completion callback.
        """
        super().__init__(
            parent,
            padding=12,
        )

        self._restore_engine = restore_engine
        self._restore_history = restore_history
        self._on_restore_completed = (
            on_restore_completed
        )

        self._destination_var = tk.StringVar()
        self._status_var = tk.StringVar(
            value="Ready to restore a backup."
        )

        self._backup_records: list[
            dict[str, Any]
        ] = []

        self._restore_button: ttk.Button | None = None

        self._build_widgets()
        self.refresh()

    def _build_widgets(self) -> None:
        """Build the restore panel controls."""
        self.columnconfigure(
            0,
            weight=1,
        )

        self.rowconfigure(
            2,
            weight=1,
        )

        ttk.Label(
            self,
            text="Restore Backup",
            font=("Segoe UI", 12, "bold"),
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 12),
        )

        selection_frame = ttk.Frame(self)

        selection_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 10),
        )

        selection_frame.columnconfigure(
            1,
            weight=1,
        )

        ttk.Label(
            selection_frame,
            text="Backup:",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        self._backup_combo = ttk.Combobox(
            selection_frame,
            state="readonly",
        )

        self._backup_combo.grid(
            row=0,
            column=1,
            sticky="ew",
            pady=5,
        )

        self._backup_combo.bind(
            "<<ComboboxSelected>>",
            self._on_backup_selected,
        )

        ttk.Button(
            selection_frame,
            text="Refresh",
            command=self.refresh,
        ).grid(
            row=0,
            column=2,
            padx=(8, 0),
            pady=5,
        )

        ttk.Label(
            selection_frame,
            text="Destination:",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        ttk.Entry(
            selection_frame,
            textvariable=self._destination_var,
        ).grid(
            row=1,
            column=1,
            sticky="ew",
            pady=5,
        )

        ttk.Button(
            selection_frame,
            text="Browse Folder",
            command=self._browse_destination,
        ).grid(
            row=1,
            column=2,
            padx=(8, 0),
            pady=5,
        )

        self._details_frame = ttk.LabelFrame(
            self,
            text="Selected Backup",
            padding=10,
        )

        self._details_frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            pady=(0, 10),
        )

        self._details_frame.columnconfigure(
            1,
            weight=1,
        )

        self._detail_vars = {
            "backup_id": tk.StringVar(),
            "source": tk.StringVar(),
            "bucket": tk.StringVar(),
            "prefix": tk.StringVar(),
            "files": tk.StringVar(),
            "size": tk.StringVar(),
            "status": tk.StringVar(),
        }

        details = [
            ("Backup ID", "backup_id"),
            ("Original Source", "source"),
            ("S3 Bucket", "bucket"),
            ("S3 Prefix", "prefix"),
            ("Files", "files"),
            ("Total Size", "size"),
            ("Status", "status"),
        ]

        for row_index, (
            label,
            variable_name,
        ) in enumerate(details):
            ttk.Label(
                self._details_frame,
                text=f"{label}:",
                font=("Segoe UI", 9, "bold"),
            ).grid(
                row=row_index,
                column=0,
                sticky="nw",
                padx=(0, 12),
                pady=3,
            )

            ttk.Label(
                self._details_frame,
                textvariable=self._detail_vars[
                    variable_name
                ],
                wraplength=650,
            ).grid(
                row=row_index,
                column=1,
                sticky="nw",
                pady=3,
            )

        action_frame = ttk.Frame(self)

        action_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(0, 8),
        )

        self._restore_button = ttk.Button(
            action_frame,
            text="Start Restore",
            command=self._start_restore,
        )

        self._restore_button.pack(
            side="left",
        )

        ttk.Label(
            self,
            textvariable=self._status_var,
            wraplength=750,
        ).grid(
            row=4,
            column=0,
            sticky="w",
        )

    def refresh(self) -> None:
        """Reload completed backups available for restoration."""
        self._backup_records = (
            self._restore_history
            .get_completed_backups()
        )

        values = []

        for backup in self._backup_records:
            values.append(
                (
                    f"Backup #{backup['backup_id']} | "
                    f"{backup['start_time']} | "
                    f"{backup['total_files']} files | "
                    f"{backup['status']}"
                )
            )

        self._backup_combo["values"] = values

        if values:
            self._backup_combo.current(0)

            self._on_backup_selected(
                None
            )
        else:
            self._backup_combo.set("")

            self._clear_details()

    def _on_backup_selected(
        self,
        _event: tk.Event | None,
    ) -> None:
        """Display information for the selected backup."""
        index = self._backup_combo.current()

        if index < 0:
            return

        if index >= len(
            self._backup_records
        ):
            return

        backup = self._backup_records[
            index
        ]

        self._detail_vars[
            "backup_id"
        ].set(
            str(backup["backup_id"])
        )

        self._detail_vars[
            "source"
        ].set(
            str(backup["source_path"])
        )

        self._detail_vars[
            "bucket"
        ].set(
            str(backup["s3_bucket"])
        )

        self._detail_vars[
            "prefix"
        ].set(
            str(backup["s3_prefix"])
        )

        self._detail_vars[
            "files"
        ].set(
            str(backup["total_files"])
        )

        self._detail_vars[
            "size"
        ].set(
            self._format_size(
                backup["total_bytes"]
            )
        )

        self._detail_vars[
            "status"
        ].set(
            str(backup["status"])
        )

        self._status_var.set(
            "Ready to restore the selected backup."
        )

    def _clear_details(self) -> None:
        """Clear selected-backup information."""
        for variable in (
            self._detail_vars.values()
        ):
            variable.set("")

        self._status_var.set(
            "No completed backups available."
        )

    def _browse_destination(self) -> None:
        """Select a local restore destination."""
        selected_directory = (
            filedialog.askdirectory(
                title="Select Restore Destination"
            )
        )

        if selected_directory:
            self._destination_var.set(
                selected_directory
            )

    def _start_restore(self) -> None:
        """Validate inputs and start restoration."""
        index = self._backup_combo.current()

        if index < 0:
            messagebox.showerror(
                "Restore Error",
                "Please select a backup to restore.",
            )
            return

        if index >= len(
            self._backup_records
        ):
            messagebox.showerror(
                "Restore Error",
                "The selected backup is no longer available.",
            )
            return

        destination = (
            self._destination_var
            .get()
            .strip()
        )

        if not destination:
            messagebox.showerror(
                "Restore Error",
                "Please select a restore destination.",
            )
            return

        destination_path = (
            Path(destination)
            .expanduser()
            .resolve()
        )

        if (
            destination_path.exists()
            and destination_path.is_file()
        ):
            messagebox.showerror(
                "Restore Error",
                "The restore destination must be a folder.",
            )
            return

        backup = self._backup_records[
            index
        ]

        backup_id = int(
            backup["backup_id"]
        )

        confirmation = messagebox.askyesno(
            "Confirm Restore",
            (
                f"Restore Backup #{backup_id} "
                f"to:\n\n"
                f"{destination_path}\n\n"
                "Existing files with the same names "
                "may be replaced.\n\n"
                "Continue?"
            ),
        )

        if not confirmation:
            return

        self._set_restore_running()

        thread = Thread(
            target=self._execute_restore,
            args=(
                backup_id,
                destination_path,
            ),
            daemon=True,
        )

        thread.start()

    def _execute_restore(
        self,
        backup_id: int,
        destination_path: Path,
    ) -> None:
        """Execute restoration in a worker thread."""
        try:
            restore = self._restore_engine.execute(
                backup_id=backup_id,
                destination_path=destination_path,
            )

            self.after(
                0,
                self._handle_restore_completed,
                restore,
            )

        except Exception as exc:
            self.after(
                0,
                self._handle_restore_failed,
                str(exc),
            )

    def _handle_restore_completed(
        self,
        restore: RestoreModel,
    ) -> None:
        """Handle a completed restore on the UI thread."""
        self._set_restore_ready()

        duration = restore.duration_seconds

        duration_text = (
            f"{duration:.2f} seconds"
            if duration is not None
            else "Unknown"
        )

        self._status_var.set(
            f"Restore of Backup #"
            f"{restore.backup_id} "
            f"completed with status "
            f"{restore.status}. "
            f"Files: "
            f"{restore.successful_files}/"
            f"{restore.total_files}. "
            f"Duration: {duration_text}."
        )

        if self._on_restore_completed is not None:
            self._on_restore_completed(
                restore
            )

        if restore.status == "COMPLETED":
            messagebox.showinfo(
                "Restore Complete",
                (
                    f"Backup #{restore.backup_id} "
                    "was restored successfully.\n\n"
                    f"Files restored: "
                    f"{restore.successful_files}\n"
                    f"Destination:\n"
                    f"{restore.destination_path}"
                ),
            )

        else:
            messagebox.showwarning(
                "Restore Completed With Errors",
                (
                    f"Backup #{restore.backup_id} "
                    f"finished with status "
                    f"{restore.status}.\n\n"
                    f"Successful files: "
                    f"{restore.successful_files}\n"
                    f"Failed files: "
                    f"{restore.failed_files}"
                ),
            )

    def _handle_restore_failed(
        self,
        error_message: str,
    ) -> None:
        """Handle a restore exception on the UI thread."""
        self._set_restore_ready()

        self._status_var.set(
            "Restore failed."
        )

        messagebox.showerror(
            "Restore Failed",
            error_message,
        )

    def _set_restore_running(self) -> None:
        """Disable restore initiation while running."""
        self._status_var.set(
            "Restore is running..."
        )

        if self._restore_button is not None:
            self._restore_button.configure(
                state="disabled"
            )

    def _set_restore_ready(self) -> None:
        """Re-enable restore initiation."""
        if self._restore_button is not None:
            self._restore_button.configure(
                state="normal"
            )

    @staticmethod
    def _format_size(
        size_bytes: int,
    ) -> str:
        """Format a byte count for display."""
        if size_bytes < 1024:
            return f"{size_bytes} B"

        if size_bytes < 1024**2:
            return (
                f"{size_bytes / 1024:.1f} KB"
            )

        if size_bytes < 1024**3:
            return (
                f"{size_bytes / 1024**2:.1f} MB"
            )

        return (
            f"{size_bytes / 1024**3:.2f} GB"
        )

    