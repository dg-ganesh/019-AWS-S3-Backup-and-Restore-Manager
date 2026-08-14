"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

S3 Settings Panel
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.services.logging_service import LoggingService
from src.services.s3_service import S3Service


class SettingsPanel(ttk.Frame):
    """Provides AWS and S3 configuration controls."""

    def __init__(
        self,
        parent: tk.Misc,
        s3_service: S3Service,
        logging_service: LoggingService,
        default_region: str = "",
        default_bucket: str = "",
        default_prefix: str = "backups/",
    ) -> None:
        """
        Initialize the settings panel.

        Args:
            parent: Parent Tkinter widget.
            s3_service: S3 service used for connection testing.
            logging_service: Application logging service.
            default_region: Initial AWS region.
            default_bucket: Initial S3 bucket.
            default_prefix: Initial S3 object prefix.
        """
        super().__init__(parent, padding=12)

        self._s3_service = s3_service
        self._logging_service = logging_service

        self._region_var = tk.StringVar(
            value=default_region
        )
        self._bucket_var = tk.StringVar(
            value=default_bucket
        )
        self._prefix_var = tk.StringVar(
            value=default_prefix
        )
        self._status_var = tk.StringVar(
            value="Connection not tested."
        )

        self._build_widgets()

    def _build_widgets(self) -> None:
        """Build the settings panel controls."""
        self.columnconfigure(1, weight=1)

        title_label = ttk.Label(
            self,
            text="AWS S3 Configuration",
            font=("Segoe UI", 12, "bold"),
        )
        title_label.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 12),
        )

        ttk.Label(
            self,
            text="AWS Region:",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        region_entry = ttk.Entry(
            self,
            textvariable=self._region_var,
            width=35,
        )
        region_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            pady=5,
        )

        ttk.Label(
            self,
            text="S3 Bucket:",
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        bucket_entry = ttk.Entry(
            self,
            textvariable=self._bucket_var,
            width=35,
        )
        bucket_entry.grid(
            row=2,
            column=1,
            sticky="ew",
            pady=5,
        )

        ttk.Label(
            self,
            text="S3 Prefix:",
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=5,
        )

        prefix_entry = ttk.Entry(
            self,
            textvariable=self._prefix_var,
            width=35,
        )
        prefix_entry.grid(
            row=3,
            column=1,
            sticky="ew",
            pady=5,
        )

        test_button = ttk.Button(
            self,
            text="Test S3 Connection",
            command=self._test_connection,
        )
        test_button.grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(12, 8),
        )

        ttk.Label(
            self,
            textvariable=self._status_var,
            wraplength=500,
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(4, 0),
        )

    def _test_connection(self) -> None:
        """Validate the configured S3 bucket."""
        region = self._region_var.get().strip()
        bucket = self._bucket_var.get().strip()

        if not region:
            message = "AWS region is required."
            self._status_var.set(message)
            self._logging_service.record_error(message)
            return

        if not bucket:
            message = "S3 bucket name is required."
            self._status_var.set(message)
            self._logging_service.record_error(message)
            return

        result = self._s3_service.test_bucket_access(
            bucket
        )

        if result.success:
            message = (
                f"Connected successfully to "
                f"'{result.bucket}' "
                f"({result.region})."
            )

            self._status_var.set(message)

            self._logging_service.record_checkpoint(
                "S3 bucket connectivity verified"
            )
        else:
            self._status_var.set(
                result.message
            )

            self._logging_service.record_checkpoint(
                "S3 bucket connectivity verification failed",
                success=False,
            )

            self._logging_service.record_error(
                result.message
            )

    def get_configuration(self) -> dict[str, str]:
        """
        Return the current S3 configuration.

        Returns:
            Dictionary containing region, bucket, and prefix.
        """
        return {
            "region": self._region_var.get().strip(),
            "bucket": self._bucket_var.get().strip(),
            "prefix": self._prefix_var.get().strip(),
        }

    def set_status(self, message: str) -> None:
        """
        Update the status message.

        Args:
            message: Message to display to the user.
        """
        self._status_var.set(message)