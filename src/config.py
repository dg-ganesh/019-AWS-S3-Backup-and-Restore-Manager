"""
Project : AWS S3 Backup & Restore Manager
Project ID : 019

Application Configuration
"""

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class AppConfig:
    """Application-wide configuration values."""

    app_name: str = "AWS S3 Backup & Restore Manager"
    app_version: str = "0.1.0"

    aws_region: str = os.getenv("AWS_REGION", "ap-south-1")
    s3_bucket: str = os.getenv("S3_BUCKET", "")
    s3_prefix: str = os.getenv("S3_PREFIX", "backups/")

    database_path: Path = Path("data") / "backup_manager.db"

    logs_directory: Path = Path("logs")
    execution_report_path: Path = (
        logs_directory / "execution_report.txt"
    )

    aws_region_environment_variable: str = "AWS_REGION"
    aws_profile_environment_variable: str = "AWS_PROFILE"


def get_config() -> AppConfig:
    """
    Return the application configuration.

    Returns:
        AppConfig: Current application configuration.
    """

    return AppConfig()