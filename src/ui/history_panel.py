"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Backup History Panel
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from src.core.history.backup_history import BackupHistory


class HistoryPanel(ttk.Frame):
    """Displays backup history and backup-file details."""

    def __init__(
        self,
        parent: tk.Misc,
        backup_history: BackupHistory,
    ) -> None:
        """
        Initialize the history panel.

        Args:
            parent: Parent Tkinter widget.
            backup_history: Backup history business service.
        """
        super().__init__(parent, padding=12)

        self._backup_history = backup_history
        self._backup_records: list[dict[str, Any]] = []

        self._build_widgets()
        self.refresh()

    def _build_widgets(self) -> None:
        """Build the history panel controls."""
        self.columnconfigure(
            0,
            weight=1,
        )

        self.rowconfigure(
            1,
            weight=1,
        )

        self.rowconfigure(
            3,
            weight=1,
        )

        ttk.Label(
            self,
            text="Backup History",
            font=("Segoe UI", 12, "bold"),
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 10),
        )

        history_frame = ttk.Frame(self)

        history_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
        )

        history_frame.columnconfigure(
            0,
            weight=1,
        )

        history_frame.rowconfigure(
            0,
            weight=1,
        )

        columns = (
            "backup_id",
            "source",
            "bucket",
            "start_time",
            "files",
            "successful",
            "failed",
            "size",
            "status",
        )

        self._history_tree = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        headings = {
            "backup_id": "ID",
            "source": "Source",
            "bucket": "S3 Bucket",
            "start_time": "Start Time",
            "files": "Files",
            "successful": "Success",
            "failed": "Failed",
            "size": "Size",
            "status": "Status",
        }

        widths = {
            "backup_id": 55,
            "source": 180,
            "bucket": 150,
            "start_time": 140,
            "files": 60,
            "successful": 70,
            "failed": 60,
            "size": 90,
            "status": 150,
        }

        for column in columns:
            self._history_tree.heading(
                column,
                text=headings[column],
            )

            self._history_tree.column(
                column,
                width=widths[column],
                anchor="w",
            )

        self._history_tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        history_scrollbar = ttk.Scrollbar(
            history_frame,
            orient="vertical",
            command=self._history_tree.yview,
        )

        history_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self._history_tree.configure(
            yscrollcommand=history_scrollbar.set
        )

        self._history_tree.bind(
            "<<TreeviewSelect>>",
            self._on_backup_selected,
        )

        button_frame = ttk.Frame(self)

        button_frame.grid(
            row=2,
            column=0,
            sticky="w",
            pady=(10, 10),
        )

        ttk.Button(
            button_frame,
            text="Refresh",
            command=self.refresh,
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ttk.Button(
            button_frame,
            text="View Selected Backup",
            command=self._view_selected_backup,
        ).pack(
            side="left",
        )

        ttk.Label(
            self,
            text="Backup Files",
            font=("Segoe UI", 11, "bold"),
        ).grid(
            row=3,
            column=0,
            sticky="nw",
            pady=(0, 8),
        )

        files_frame = ttk.Frame(self)

        files_frame.grid(
            row=4,
            column=0,
            sticky="nsew",
        )

        files_frame.columnconfigure(
            0,
            weight=1,
        )

        files_frame.rowconfigure(
            0,
            weight=1,
        )

        file_columns = (
            "relative_path",
            "s3_key",
            "size",
            "status",
            "version_id",
            "etag",
        )

        self._files_tree = ttk.Treeview(
            files_frame,
            columns=file_columns,
            show="headings",
            selectmode="browse",
        )

        file_headings = {
            "relative_path": "Relative Path",
            "s3_key": "S3 Key",
            "size": "Size",
            "status": "Upload Status",
            "version_id": "Version ID",
            "etag": "ETag",
        }

        file_widths = {
            "relative_path": 180,
            "s3_key": 260,
            "size": 90,
            "status": 110,
            "version_id": 180,
            "etag": 180,
        }

        for column in file_columns:
            self._files_tree.heading(
                column,
                text=file_headings[column],
            )

            self._files_tree.column(
                column,
                width=file_widths[column],
                anchor="w",
            )

        self._files_tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        files_scrollbar = ttk.Scrollbar(
            files_frame,
            orient="vertical",
            command=self._files_tree.yview,
        )

        files_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self._files_tree.configure(
            yscrollcommand=files_scrollbar.set
        )

    def refresh(self) -> None:
        """Reload backup history from SQLite."""
        self._clear_history()

        self._backup_records = (
            self._backup_history.get_all_backups()
        )

        for backup in self._backup_records:
            self._history_tree.insert(
                "",
                "end",
                values=(
                    backup["backup_id"],
                    backup["source_path"],
                    backup["s3_bucket"],
                    backup["start_time"],
                    backup["total_files"],
                    backup["successful_files"],
                    backup["failed_files"],
                    self._format_size(
                        backup["total_bytes"]
                    ),
                    backup["status"],
                ),
            )

        self._clear_file_details()

    def _clear_history(self) -> None:
        """Remove all backup rows from the history tree."""
        for item in self._history_tree.get_children():
            self._history_tree.delete(item)

    def _clear_file_details(self) -> None:
        """Remove all file rows from the file details tree."""
        for item in self._files_tree.get_children():
            self._files_tree.delete(item)

    def _on_backup_selected(
        self,
        _event: tk.Event,
    ) -> None:
        """Load file details for the selected backup."""
        selected = self._history_tree.selection()

        if not selected:
            return

        item = self._history_tree.item(
            selected[0]
        )

        values = item.get("values", [])

        if not values:
            return

        backup_id = int(values[0])

        self._load_backup_files(
            backup_id
        )

    def _load_backup_files(
        self,
        backup_id: int,
    ) -> None:
        """Load file-level records for a backup."""
        self._clear_file_details()

        files = self._backup_history.get_backup_files(
            backup_id
        )

        for backup_file in files:
            self._files_tree.insert(
                "",
                "end",
                values=(
                    backup_file["relative_path"],
                    backup_file["s3_key"],
                    self._format_size(
                        backup_file["file_size"]
                    ),
                    backup_file["upload_status"],
                    backup_file["version_id"] or "",
                    backup_file["etag"] or "",
                ),
            )

    def _view_selected_backup(self) -> None:
        """Display the selected backup's details."""
        selected = self._history_tree.selection()

        if not selected:
            return

        item = self._history_tree.item(
            selected[0]
        )

        values = item.get("values", [])

        if not values:
            return

        backup_id = int(values[0])

        summary = self._backup_history.get_backup_summary(
            backup_id
        )

        if summary is None:
            return

        detail_window = tk.Toplevel(
            self
        )

        detail_window.title(
            f"Backup #{backup_id} Details"
        )

        detail_window.geometry(
            "600x450"
        )

        detail_frame = ttk.Frame(
            detail_window,
            padding=15,
        )

        detail_frame.pack(
            fill="both",
            expand=True,
        )

        details = [
            ("Backup ID", summary["backup_id"]),
            ("Source", summary["source_path"]),
            ("S3 Bucket", summary["s3_bucket"]),
            ("S3 Prefix", summary["s3_prefix"]),
            ("Start Time", summary["start_time"]),
            ("End Time", summary["end_time"] or ""),
            ("Total Files", summary["total_files"]),
            (
                "Successful Files",
                summary["successful_files"],
            ),
            (
                "Failed Files",
                summary["failed_files"],
            ),
            (
                "Total Size",
                self._format_size(
                    summary["total_bytes"]
                ),
            ),
            ("Status", summary["status"]),
        ]

        for row_index, (label, value) in enumerate(
            details
        ):
            ttk.Label(
                detail_frame,
                text=f"{label}:",
                font=("Segoe UI", 9, "bold"),
            ).grid(
                row=row_index,
                column=0,
                sticky="nw",
                padx=(0, 15),
                pady=4,
            )

            ttk.Label(
                detail_frame,
                text=str(value),
                wraplength=400,
            ).grid(
                row=row_index,
                column=1,
                sticky="nw",
                pady=4,
            )

    @staticmethod
    def _format_size(
        size_bytes: int,
    ) -> str:
        """Format a byte count for display."""
        if size_bytes < 1024:
            return f"{size_bytes} B"

        if size_bytes < 1024**2:
            return f"{size_bytes / 1024:.1f} KB"

        if size_bytes < 1024**3:
            return f"{size_bytes / 1024**2:.1f} MB"

        return f"{size_bytes / 1024**3:.2f} GB"