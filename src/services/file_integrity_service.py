"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

File Integrity Service
"""

from __future__ import annotations

import hashlib
from pathlib import Path


class FileIntegrityService:
    """Provides SHA-256 file integrity operations."""

    DEFAULT_CHUNK_SIZE = 1024 * 1024  # 1 MB

    def calculate_sha256(
        self,
        file_path: str | Path,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ) -> str:
        """
        Calculate the SHA-256 hash of a local file.

        The file is processed in chunks so that large files
        do not need to be loaded entirely into memory.

        Args:
            file_path: Local file to hash.
            chunk_size: Number of bytes read per iteration.

        Returns:
            Lowercase hexadecimal SHA-256 hash.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the path is not a file or chunk size
                is invalid.
            OSError: If the file cannot be read.
        """
        path = (
            Path(file_path)
            .expanduser()
            .resolve()
        )

        if not path.exists():
            raise FileNotFoundError(
                f"File does not exist: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Path is not a file: {path}"
            )

        if chunk_size <= 0:
            raise ValueError(
                "Chunk size must be greater than zero."
            )

        sha256 = hashlib.sha256()

        with path.open(
            "rb"
        ) as file_handle:
            while True:
                chunk = file_handle.read(
                    chunk_size
                )

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    def files_match(
        self,
        first_file: str | Path,
        second_file: str | Path,
    ) -> bool:
        """
        Compare two local files using SHA-256.

        Args:
            first_file: First file to compare.
            second_file: Second file to compare.

        Returns:
            True when both files have identical SHA-256 hashes.
        """
        first_hash = self.calculate_sha256(
            first_file
        )

        second_hash = self.calculate_sha256(
            second_file
        )

        return first_hash == second_hash

    def calculate_file_size(
        self,
        file_path: str | Path,
    ) -> int:
        """
        Return the size of a local file.

        Args:
            file_path: Local file.

        Returns:
            File size in bytes.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the path is not a file.
        """
        path = (
            Path(file_path)
            .expanduser()
            .resolve()
        )

        if not path.exists():
            raise FileNotFoundError(
                f"File does not exist: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Path is not a file: {path}"
            )

        return path.stat().st_size