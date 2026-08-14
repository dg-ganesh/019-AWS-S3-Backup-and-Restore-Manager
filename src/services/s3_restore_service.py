"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Amazon S3 Restore Service
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


@dataclass(frozen=True)
class S3DownloadResult:
    """Result of an S3 object download."""

    success: bool
    message: str
    local_path: str | None = None
    etag: str | None = None
    version_id: str | None = None


class S3RestoreService:
    """Provides controlled S3 object download operations."""

    def __init__(
        self,
        region_name: str,
    ) -> None:
        """
        Initialize the S3 restore service.

        Args:
            region_name: AWS region used for S3 operations.
        """
        self._region_name = region_name

        self._client = boto3.client(
            "s3",
            region_name=self._region_name,
        )

    def download_file(
        self,
        bucket_name: str,
        object_key: str,
        destination_path: str | Path,
        version_id: str | None = None,
    ) -> S3DownloadResult:
        """
        Download an S3 object to a local file.

        If a Version ID is supplied, that specific S3 object
        version is restored.

        Args:
            bucket_name: Source S3 bucket.
            object_key: S3 object key.
            destination_path: Local destination file.
            version_id: Optional S3 object Version ID.

        Returns:
            S3DownloadResult containing download information.
        """
        bucket = bucket_name.strip()
        key = object_key.strip()

        destination = (
            Path(destination_path)
            .expanduser()
            .resolve()
        )

        if not bucket:
            return S3DownloadResult(
                success=False,
                message="S3 bucket name cannot be empty.",
            )

        if not key:
            return S3DownloadResult(
                success=False,
                message="S3 object key cannot be empty.",
            )

        try:
            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            download_kwargs = {
                "Bucket": bucket,
                "Key": key,
            }

            if version_id:
                download_kwargs["VersionId"] = (
                    version_id
                )

            self._client.download_file(
                Bucket=download_kwargs["Bucket"],
                Key=download_kwargs["Key"],
                Filename=str(destination),
                **(
                    {
                        "ExtraArgs": {
                            "VersionId": version_id
                        }
                    }
                    if version_id
                    else {}
                ),
            )

            metadata_kwargs = {
                "Bucket": bucket,
                "Key": key,
            }

            if version_id:
                metadata_kwargs["VersionId"] = (
                    version_id
                )

            metadata = self._client.head_object(
                **metadata_kwargs
            )

            etag = metadata.get("ETag")
            returned_version_id = metadata.get(
                "VersionId"
            )

            return S3DownloadResult(
                success=True,
                message="File restored successfully.",
                local_path=str(destination),
                etag=etag,
                version_id=returned_version_id,
            )

        except ClientError as exc:
            error_code = exc.response.get(
                "Error",
                {},
            ).get(
                "Code",
                "Unknown",
            )

            return S3DownloadResult(
                success=False,
                message=(
                    f"S3 download failed for "
                    f"'{key}'. "
                    f"AWS error: {error_code}."
                ),
                local_path=str(destination),
            )

        except BotoCoreError as exc:
            return S3DownloadResult(
                success=False,
                message=(
                    f"AWS SDK error during restore: "
                    f"{exc}"
                ),
                local_path=str(destination),
            )

        except OSError as exc:
            return S3DownloadResult(
                success=False,
                message=(
                    f"Unable to create or write "
                    f"restore destination "
                    f"'{destination}': {exc}"
                ),
                local_path=str(destination),
            )

        except Exception as exc:
            return S3DownloadResult(
                success=False,
                message=(
                    f"Unexpected S3 restore error: "
                    f"{exc}"
                ),
                local_path=str(destination),
            )