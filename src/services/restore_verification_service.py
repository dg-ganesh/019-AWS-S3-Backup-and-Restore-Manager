"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Restore Verification Service
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.services.file_integrity_service import (
    FileIntegrityService,
)


@dataclass(frozen=True)
class RestoreFileVerificationResult:
    """Result of verifying one restored file."""

    success: bool

    status: str

    message: str

    relative_path: str

    expected_size: int | None = None

    actual_size: int | None = None

    expected_sha256: str | None = None

    actual_sha256: str | None = None

    local_path: str | None = None


class RestoreVerificationService:
    """Verifies files produced by a restore operation."""

    def __init__(
        self,
        file_integrity_service: FileIntegrityService,
    ) -> None:
        """
        Initialize the restore verification service.

        Args:
            file_integrity_service:
                Service used for file size and SHA-256
                calculations.
        """
        self._file_integrity_service = (
            file_integrity_service
        )

    def verify_file(
        self,
        local_path: str | Path,
        relative_path: str,
        expected_size: int | None = None,
        expected_sha256: str | None = None,
    ) -> RestoreFileVerificationResult:
        """
        Verify one restored local file.

        Args:
            local_path:
                Path to the restored file.
            relative_path:
                Original relative path recorded by the backup.
            expected_size:
                Expected size from the backup record.
            expected_sha256:
                Expected SHA-256 hash when available.

        Returns:
            RestoreFileVerificationResult.
        """
        path = (
            Path(local_path)
            .expanduser()
            .resolve()
        )

        if not path.exists():
            return RestoreFileVerificationResult(
                success=False,
                status="MISSING",
                message=(
                    "Restored file does not exist."
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                local_path=str(path),
            )

        if not path.is_file():
            return RestoreFileVerificationResult(
                success=False,
                status="FAILED",
                message=(
                    "Restore path exists but is not "
                    "a file."
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                local_path=str(path),
            )

        try:
            actual_size = (
                self._file_integrity_service
                .calculate_file_size(path)
            )

            actual_sha256 = (
                self._file_integrity_service
                .calculate_sha256(path)
            )

            if (
                expected_size is not None
                and actual_size != expected_size
            ):
                return RestoreFileVerificationResult(
                    success=False,
                    status="MISMATCH",
                    message=(
                        "Restored file size does not "
                        "match the expected size."
                    ),
                    relative_path=relative_path,
                    expected_size=expected_size,
                    actual_size=actual_size,
                    expected_sha256=(
                        expected_sha256
                    ),
                    actual_sha256=actual_sha256,
                    local_path=str(path),
                )

            if (
                expected_sha256 is not None
                and actual_sha256
                != expected_sha256
            ):
                return RestoreFileVerificationResult(
                    success=False,
                    status="MISMATCH",
                    message=(
                        "Restored file SHA-256 does "
                        "not match the expected hash."
                    ),
                    relative_path=relative_path,
                    expected_size=expected_size,
                    actual_size=actual_size,
                    expected_sha256=(
                        expected_sha256
                    ),
                    actual_sha256=actual_sha256,
                    local_path=str(path),
                )

            return RestoreFileVerificationResult(
                success=True,
                status="VERIFIED",
                message=(
                    "Restored file verified successfully."
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                actual_size=actual_size,
                expected_sha256=expected_sha256,
                actual_sha256=actual_sha256,
                local_path=str(path),
            )

        except FileNotFoundError:
            return RestoreFileVerificationResult(
                success=False,
                status="MISSING",
                message=(
                    "Restored file could not be found "
                    "during verification."
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                local_path=str(path),
            )

        except (OSError, ValueError) as exc:
            return RestoreFileVerificationResult(
                success=False,
                status="FAILED",
                message=(
                    f"Unable to verify restored file: "
                    f"{exc}"
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                local_path=str(path),
            )

        except Exception as exc:
            return RestoreFileVerificationResult(
                success=False,
                status="FAILED",
                message=(
                    f"Unexpected restore verification "
                    f"error: {exc}"
                ),
                relative_path=relative_path,
                expected_size=expected_size,
                expected_sha256=expected_sha256,
                local_path=str(path),
            )