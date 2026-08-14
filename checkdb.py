import sqlite3
from pathlib import Path


DB_PATH = Path("data") / "backup_manager.db"


def main():
    print("=" * 80)
    print("PROJECT 019 - AWS S3 BACKUP & RESTORE MANAGER")
    print("=" * 80)

    print(f"Database: {DB_PATH.resolve()}")
    print()

    if not DB_PATH.exists():
        print("ERROR: Database file does not exist.")
        return

    print("Database exists: YES")
    print()

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        print(f"Database integrity: {integrity}")
        print()

        print("-" * 80)
        print("TABLES")
        print("-" * 80)

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        for table in tables:
            print(table["name"])

        print()

        print("-" * 80)
        print("BACKUP SUMMARY")
        print("-" * 80)

        backups = connection.execute(
            """
            SELECT
                backup_id,
                source_path,
                s3_bucket,
                s3_prefix,
                start_time,
                end_time,
                total_files,
                successful_files,
                failed_files,
                total_bytes,
                status
            FROM backups
            ORDER BY backup_id
            """
        ).fetchall()

        if not backups:
            print("No backup records found.")

        else:
            for backup in backups:
                print(
                    f"Backup ID       : "
                    f"{backup['backup_id']}"
                )

                print(
                    f"Source          : "
                    f"{backup['source_path']}"
                )

                print(
                    f"S3 Bucket       : "
                    f"{backup['s3_bucket']}"
                )

                print(
                    f"S3 Prefix       : "
                    f"{backup['s3_prefix']}"
                )

                print(
                    f"Start Time      : "
                    f"{backup['start_time']}"
                )

                print(
                    f"End Time        : "
                    f"{backup['end_time']}"
                )

                print(
                    f"Total Files     : "
                    f"{backup['total_files']}"
                )

                print(
                    f"Successful      : "
                    f"{backup['successful_files']}"
                )

                print(
                    f"Failed          : "
                    f"{backup['failed_files']}"
                )

                print(
                    f"Total Bytes     : "
                    f"{backup['total_bytes']}"
                )

                print(
                    f"Status          : "
                    f"{backup['status']}"
                )

                print()
                print("Files:")

                files = connection.execute(
                    """
                    SELECT
                        backup_file_id,
                        relative_path,
                        s3_key,
                        file_size,
                        upload_status,
                        sha256_hash,
                        version_id,
                        etag,
                        timestamp
                    FROM backup_files
                    WHERE backup_id = ?
                    ORDER BY backup_file_id
                    """,
                    (backup["backup_id"],),
                ).fetchall()

                if not files:
                    print("  No files recorded.")

                else:
                    for file_record in files:
                        print(
                            f"  File ID       : "
                            f"{file_record['backup_file_id']}"
                        )

                        print(
                            f"  Relative Path : "
                            f"{file_record['relative_path']}"
                        )

                        print(
                            f"  S3 Key        : "
                            f"{file_record['s3_key']}"
                        )

                        print(
                            f"  Size          : "
                            f"{file_record['file_size']} bytes"
                        )

                        print(
                            f"  SHA-256       : "
                            f"{file_record['sha256_hash']}"
                        )

                        print(
                            f"  Upload Status : "
                            f"{file_record['upload_status']}"
                        )

                        print(
                            f"  Version ID    : "
                            f"{file_record['version_id']}"
                        )

                        print(
                            f"  ETag          : "
                            f"{file_record['etag']}"
                        )

                        print(
                            f"  Timestamp     : "
                            f"{file_record['timestamp']}"
                        )

                        print()

                print("-" * 80)

        print()
        print("Database verification completed.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()