"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Local File Service
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileMetadata:
    """Metadata describing a local file."""

    path: Path
    relative_path: str
    size_bytes: int


class FileService:
    """Provides local filesystem operations for backup workflows."""

    def validate_source(self, source_path: str | Path) -> Path:
        """
        Validate a local backup source.

        Args:
            source_path: File or directory selected for backup.

        Returns:
            Resolved source path.

        Raises:
            ValueError: If the source does not exist or is inaccessible.
        """
        path = Path(source_path).expanduser().resolve()

        if not path.exists():
            raise ValueError(
                f"Backup source does not exist: {path}"
            )

        if not path.is_file() and not path.is_dir():
            raise ValueError(
                f"Backup source is not a file or directory: {path}"
            )

        if not self.is_accessible(path):
            raise ValueError(
                f"Backup source is not accessible: {path}"
            )

        return path

    def is_accessible(self, path: Path) -> bool:
        """
        Determine whether a path is accessible.

        Args:
            path: File or directory path.

        Returns:
            True when the path can be accessed.
        """
        try:
            if path.is_file():
                with path.open("rb"):
                    return True

            if path.is_dir():
                next(path.iterdir(), None)
                return True

        except (OSError, PermissionError):
            return False

        return False

    def list_files(self, source_path: str | Path) -> list[Path]:
        """
        Return all files contained in the backup source.

        For a single file, the returned list contains that file.

        For a directory, files are discovered recursively.

        Args:
            source_path: File or directory to inspect.

        Returns:
            Sorted list of files.
        """
        source = self.validate_source(source_path)

        if source.is_file():
            return [source]

        files = [
            path
            for path in source.rglob("*")
            if path.is_file()
        ]

        return sorted(
            files,
            key=lambda path: str(path).lower(),
        )

    def get_file_size(self, file_path: str | Path) -> int:
        """
        Return the size of a local file.

        Args:
            file_path: Path to the file.

        Returns:
            File size in bytes.

        Raises:
            ValueError: If the path is not a file.
        """
        path = Path(file_path).expanduser().resolve()

        if not path.is_file():
            raise ValueError(
                f"Path is not a file: {path}"
            )

        try:
            return path.stat().st_size
        except OSError as exc:
            raise ValueError(
                f"Unable to read file metadata: {path}"
            ) from exc

    def get_relative_path(
        self,
        file_path: str | Path,
        source_path: str | Path,
    ) -> str:
        """
        Return a file path relative to the backup source.

        Args:
            file_path: File being backed up.
            source_path: Original backup source.

        Returns:
            Relative path using forward-slash separators.
        """
        file = Path(file_path).expanduser().resolve()
        source = Path(source_path).expanduser().resolve()

        if source.is_file():
            return file.name

        try:
            relative_path = file.relative_to(source)
        except ValueError as exc:
            raise ValueError(
                f"File '{file}' is outside backup source '{source}'."
            ) from exc

        return relative_path.as_posix()

    def collect_metadata(
        self,
        source_path: str | Path,
    ) -> list[FileMetadata]:
        """
        Collect metadata for all files in a backup source.

        Args:
            source_path: File or directory to inspect.

        Returns:
            List of FileMetadata objects.
        """
        source = self.validate_source(source_path)
        files = self.list_files(source)

        metadata: list[FileMetadata] = []

        for file_path in files:
            metadata.append(
                FileMetadata(
                    path=file_path,
                    relative_path=self.get_relative_path(
                        file_path,
                        source,
                    ),
                    size_bytes=self.get_file_size(
                        file_path
                    ),
                )
            )

        return metadata

    def get_total_size(
        self,
        files: list[FileMetadata],
    ) -> int:
        """
        Calculate the combined size of files.

        Args:
            files: File metadata records.

        Returns:
            Total size in bytes.
        """
        return sum(
            file_metadata.size_bytes
            for file_metadata in files
        )