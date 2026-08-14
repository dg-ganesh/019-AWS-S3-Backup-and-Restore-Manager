"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Amazon S3 Service
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


@dataclass(frozen=True)
class S3ConnectionResult:
    """Result of an S3 connectivity test."""

    success: bool
    message: str
    bucket: str | None = None
    region: str | None = None


@dataclass(frozen=True)
class S3UploadResult:
    """Result of an S3 object upload."""

    success: bool
    message: str
    etag: str | None = None
    version_id: str | None = None


class S3Service:
    """Provides controlled interaction with Amazon S3."""

    def __init__(self, region_name: str) -> None:
        """
        Initialize the S3 service.

        Args:
            region_name: AWS region used to create the S3 client.
        """
        self._region_name = region_name

        self._client = boto3.client(
            "s3",
            region_name=self._region_name,
        )

    def test_bucket_access(
        self,
        bucket_name: str,
    ) -> S3ConnectionResult:
        """
        Test whether the configured S3 bucket can be accessed.

        Args:
            bucket_name: Name of the S3 bucket to validate.

        Returns:
            S3ConnectionResult containing the test result.
        """
        if not bucket_name.strip():
            return S3ConnectionResult(
                success=False,
                message="S3 bucket name cannot be empty.",
            )

        try:
            response = self._client.head_bucket(
                Bucket=bucket_name.strip()
            )

            response_region = response.get(
                "ResponseMetadata",
                {},
            ).get(
                "HTTPHeaders",
                {},
            ).get(
                "x-amz-bucket-region",
                self._region_name,
            )

            return S3ConnectionResult(
                success=True,
                message=(
                    "S3 bucket access verified successfully."
                ),
                bucket=bucket_name.strip(),
                region=response_region,
            )

        except ClientError as exc:
            error_code = exc.response.get(
                "Error",
                {},
            ).get(
                "Code",
                "Unknown",
            )

            return S3ConnectionResult(
                success=False,
                message=(
                    f"Unable to access S3 bucket "
                    f"'{bucket_name.strip()}'. "
                    f"AWS error: {error_code}."
                ),
                bucket=bucket_name.strip(),
            )

        except BotoCoreError as exc:
            return S3ConnectionResult(
                success=False,
                message=f"AWS SDK error: {exc}",
                bucket=bucket_name.strip(),
            )

        except Exception as exc:
            return S3ConnectionResult(
                success=False,
                message=f"Unexpected S3 error: {exc}",
                bucket=bucket_name.strip(),
            )

    def get_bucket_region(
        self,
        bucket_name: str,
    ) -> str | None:
        """
        Retrieve the AWS region associated with an S3 bucket.

        Args:
            bucket_name: Name of the S3 bucket.

        Returns:
            Bucket region when available, otherwise None.
        """
        if not bucket_name.strip():
            return None

        try:
            response = self._client.get_bucket_location(
                Bucket=bucket_name.strip()
            )

            location = response.get(
                "LocationConstraint"
            )

            if location is None:
                return "us-east-1"

            return location

        except (ClientError, BotoCoreError):
            return None

    def list_bucket_objects(
        self,
        bucket_name: str,
        prefix: str = "",
    ) -> list[str]:
        """
        List object keys in an S3 bucket.

        Args:
            bucket_name: Name of the S3 bucket.
            prefix: Optional object-key prefix.

        Returns:
            List of object keys.
        """
        if not bucket_name.strip():
            return []

        object_keys: list[str] = []

        try:
            paginator = self._client.get_paginator(
                "list_objects_v2"
            )

            pages = paginator.paginate(
                Bucket=bucket_name.strip(),
                Prefix=prefix,
            )

            for page in pages:
                for item in page.get(
                    "Contents",
                    [],
                ):
                    key = item.get("Key")

                    if key:
                        object_keys.append(key)

        except (ClientError, BotoCoreError):
            return []

        return object_keys

    def upload_file(
        self,
        bucket_name: str,
        file_path: str | Path,
        object_key: str,
    ) -> S3UploadResult:
        """
        Upload a local file to Amazon S3.

        After uploading, retrieve the resulting S3 object
        metadata so that ETag and VersionId can be persisted.

        Args:
            bucket_name: Destination S3 bucket.
            file_path: Local file to upload.
            object_key: Destination S3 object key.

        Returns:
            S3UploadResult containing upload metadata.
        """
        path = Path(file_path).expanduser().resolve()

        bucket = bucket_name.strip()
        key = object_key.strip()

        if not bucket:
            return S3UploadResult(
                success=False,
                message="S3 bucket name cannot be empty.",
            )

        if not path.is_file():
            return S3UploadResult(
                success=False,
                message=f"Local file does not exist: {path}",
            )

        if not key:
            return S3UploadResult(
                success=False,
                message="S3 object key cannot be empty.",
            )

        try:
            # Upload the file.
            self._client.upload_file(
                Filename=str(path),
                Bucket=bucket,
                Key=key,
            )

            # Retrieve metadata for the object that was
            # just uploaded.
            metadata = self._client.head_object(
                Bucket=bucket,
                Key=key,
            )

            etag = metadata.get("ETag")
            version_id = metadata.get("VersionId")

            return S3UploadResult(
                success=True,
                message="File uploaded successfully.",
                etag=etag,
                version_id=version_id,
            )

        except ClientError as exc:
            error_code = exc.response.get(
                "Error",
                {},
            ).get(
                "Code",
                "Unknown",
            )

            return S3UploadResult(
                success=False,
                message=(
                    f"S3 upload failed for "
                    f"'{path.name}'. "
                    f"AWS error: {error_code}."
                ),
            )

        except BotoCoreError as exc:
            return S3UploadResult(
                success=False,
                message=f"AWS SDK error during upload: {exc}",
            )

        except OSError as exc:
            return S3UploadResult(
                success=False,
                message=(
                    f"Unable to access local file "
                    f"'{path}': {exc}"
                ),
            )

        except Exception as exc:
            return S3UploadResult(
                success=False,
                message=(
                    f"Unexpected S3 upload error: {exc}"
                ),
            )