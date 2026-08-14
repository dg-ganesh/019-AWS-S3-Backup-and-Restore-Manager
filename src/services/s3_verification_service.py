"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Amazon S3 Verification Service
"""

from __future__ import annotations

from dataclasses import dataclass

import boto3
from botocore.exceptions import BotoCoreError, ClientError


@dataclass(frozen=True)
class S3VerificationResult:
    """Result of verifying one S3 object."""

    success: bool
    status: str
    message: str

    object_exists: bool = False

    expected_size: int | None = None
    actual_size: int | None = None

    expected_etag: str | None = None
    actual_etag: str | None = None

    expected_version_id: str | None = None
    actual_version_id: str | None = None


class S3VerificationService:
    """Verifies S3 objects against recorded backup metadata."""

    def __init__(
        self,
        region_name: str,
    ) -> None:
        """
        Initialize the S3 verification service.

        Args:
            region_name: AWS region used for S3 operations.
        """
        self._region_name = region_name

        self._client = boto3.client(
            "s3",
            region_name=self._region_name,
        )

    def verify_object(
        self,
        bucket_name: str,
        object_key: str,
        expected_size: int | None = None,
        expected_etag: str | None = None,
        expected_version_id: str | None = None,
    ) -> S3VerificationResult:
        """
        Verify an S3 object against expected metadata.

        Args:
            bucket_name: S3 bucket containing the object.
            object_key: S3 object key.
            expected_size: Size recorded during backup.
            expected_etag: ETag recorded during backup.
            expected_version_id: Version ID recorded during backup.

        Returns:
            S3VerificationResult containing verification details.
        """
        bucket = bucket_name.strip()
        key = object_key.strip()

        if not bucket:
            return S3VerificationResult(
                success=False,
                status="FAILED",
                message="S3 bucket name cannot be empty.",
            )

        if not key:
            return S3VerificationResult(
                success=False,
                status="FAILED",
                message="S3 object key cannot be empty.",
            )

        try:
            head_kwargs = {
                "Bucket": bucket,
                "Key": key,
            }

            if expected_version_id:
                head_kwargs["VersionId"] = (
                    expected_version_id
                )

            response = self._client.head_object(
                **head_kwargs
            )

            actual_size = response.get(
                "ContentLength"
            )

            actual_etag = response.get(
                "ETag"
            )

            actual_version_id = response.get(
                "VersionId"
            )

            size_matches = (
                expected_size is None
                or actual_size == expected_size
            )

            etag_matches = (
                expected_etag is None
                or actual_etag == expected_etag
            )

            version_matches = (
                expected_version_id is None
                or actual_version_id
                == expected_version_id
            )

            if not size_matches:
                return S3VerificationResult(
                    success=False,
                    status="MISMATCH",
                    message=(
                        "S3 object size does not match "
                        "the recorded backup metadata."
                    ),
                    object_exists=True,
                    expected_size=expected_size,
                    actual_size=actual_size,
                    expected_etag=expected_etag,
                    actual_etag=actual_etag,
                    expected_version_id=(
                        expected_version_id
                    ),
                    actual_version_id=(
                        actual_version_id
                    ),
                )

            if not etag_matches:
                return S3VerificationResult(
                    success=False,
                    status="MISMATCH",
                    message=(
                        "S3 object ETag does not match "
                        "the recorded backup metadata."
                    ),
                    object_exists=True,
                    expected_size=expected_size,
                    actual_size=actual_size,
                    expected_etag=expected_etag,
                    actual_etag=actual_etag,
                    expected_version_id=(
                        expected_version_id
                    ),
                    actual_version_id=(
                        actual_version_id
                    ),
                )

            if not version_matches:
                return S3VerificationResult(
                    success=False,
                    status="MISMATCH",
                    message=(
                        "S3 object Version ID does not "
                        "match the recorded backup metadata."
                    ),
                    object_exists=True,
                    expected_size=expected_size,
                    actual_size=actual_size,
                    expected_etag=expected_etag,
                    actual_etag=actual_etag,
                    expected_version_id=(
                        expected_version_id
                    ),
                    actual_version_id=(
                        actual_version_id
                    ),
                )

            return S3VerificationResult(
                success=True,
                status="VERIFIED",
                message=(
                    "S3 object verified successfully."
                ),
                object_exists=True,
                expected_size=expected_size,
                actual_size=actual_size,
                expected_etag=expected_etag,
                actual_etag=actual_etag,
                expected_version_id=(
                    expected_version_id
                ),
                actual_version_id=(
                    actual_version_id
                ),
            )

        except ClientError as exc:
            error_code = exc.response.get(
                "Error",
                {},
            ).get(
                "Code",
                "Unknown",
            )

            if error_code in {
                "404",
                "NoSuchKey",
                "NotFound",
            }:
                return S3VerificationResult(
                    success=False,
                    status="MISSING",
                    message=(
                        f"S3 object '{key}' was not found."
                    ),
                    object_exists=False,
                    expected_size=expected_size,
                    expected_etag=expected_etag,
                    expected_version_id=(
                        expected_version_id
                    ),
                )

            return S3VerificationResult(
                success=False,
                status="FAILED",
                message=(
                    f"Unable to verify S3 object "
                    f"'{key}'. AWS error: "
                    f"{error_code}."
                ),
                expected_size=expected_size,
                expected_etag=expected_etag,
                expected_version_id=(
                    expected_version_id
                ),
            )

        except BotoCoreError as exc:
            return S3VerificationResult(
                success=False,
                status="FAILED",
                message=(
                    f"AWS SDK error during "
                    f"S3 verification: {exc}"
                ),
                expected_size=expected_size,
                expected_etag=expected_etag,
                expected_version_id=(
                    expected_version_id
                ),
            )

        except Exception as exc:
            return S3VerificationResult(
                success=False,
                status="FAILED",
                message=(
                    f"Unexpected S3 verification "
                    f"error: {exc}"
                ),
                expected_size=expected_size,
                expected_etag=expected_etag,
                expected_version_id=(
                    expected_version_id
                ),
            )