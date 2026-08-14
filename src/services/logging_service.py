"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Application Logging Service
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from time import perf_counter


class LoggingService:
    """Manages application logging and execution reports."""

    def __init__(
        self,
        log_directory: Path,
        application_version: str,
    ) -> None:
        """
        Initialize the logging service.

        Args:
            log_directory: Directory for runtime log artifacts.
            application_version: Current application version.
        """
        self._log_directory = log_directory
        self._application_version = application_version
        self._report_path = (
            self._log_directory / "execution_report.txt"
        )
        self._start_time = datetime.now()
        self._start_counter = perf_counter()
        self._last_successful_checkpoint = "None"
        self._checkpoints: list[str] = []
        self._errors: list[str] = []

        self._log_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    @property
    def report_path(self) -> Path:
        """Return the execution report path."""
        return self._report_path

    def start_execution(self) -> None:
        """Start a new execution report."""
        self._start_time = datetime.now()
        self._start_counter = perf_counter()
        self._last_successful_checkpoint = "None"
        self._checkpoints.clear()
        self._errors.clear()

        self._write_report(status="RUNNING")

    def record_checkpoint(
        self,
        checkpoint: str,
        success: bool = True,
    ) -> None:
        """
        Record an execution checkpoint.

        Args:
            checkpoint: Description of the checkpoint.
            success: Whether the checkpoint completed successfully.
        """
        status = "PASS" if success else "FAIL"

        entry = f"{status} - {checkpoint}"
        self._checkpoints.append(entry)

        if success:
            self._last_successful_checkpoint = checkpoint

        self._write_report(status=status)

    def record_error(self, error_message: str) -> None:
        """
        Record an execution error.

        Args:
            error_message: Error description.
        """
        self._errors.append(error_message)
        self._write_report(status="FAIL")

    def complete_execution(self, success: bool = True) -> None:
        """
        Complete the execution report.

        Args:
            success: Final execution status.
        """
        status = "PASS" if success else "FAIL"
        self._write_report(status=status)

    def _write_report(self, status: str) -> None:
        """Write the current execution state to the report."""
        end_time = datetime.now()
        duration = perf_counter() - self._start_counter

        lines = [
            "AWS S3 Backup & Restore Manager",
            "Execution Report",
            "=" * 60,
            f"Application Version : {self._application_version}",
            f"Execution Start     : "
            f"{self._start_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Report Updated      : "
            f"{end_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Execution Duration  : {duration:.3f} seconds",
            f"Status              : {status}",
            "",
            "Execution Checkpoints",
            "-" * 60,
        ]

        if self._checkpoints:
            lines.extend(self._checkpoints)
        else:
            lines.append("No checkpoints recorded.")

        lines.extend(
            [
                "",
                "Last Successful Checkpoint",
                "-" * 60,
                self._last_successful_checkpoint,
                "",
                "Errors",
                "-" * 60,
            ]
        )

        if self._errors:
            lines.extend(self._errors)
        else:
            lines.append("None")

        lines.append("")

        self._report_path.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )