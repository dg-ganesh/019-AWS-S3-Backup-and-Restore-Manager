![Project Poster](screenshots/poster.png)

---

## 2. Project Badges

![Python](https://img.shields.io/badge/Python-3.x-blue)
![AWS S3](https://img.shields.io/badge/AWS-S3-orange)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Tkinter](https://img.shields.io/badge/UI-Tkinter-green)
![PyInstaller](https://img.shields.io/badge/Build-PyInstaller-blue)
![Status](https://img.shields.io/badge/Status-Active%20Development-yellow)

---

## 3. Screenshots

### Home Screen and S3 Connection

![Home Screen and S3 Connection](screenshots/homescreen-and-s3connection-confirmation.PNG)

### Backup Screen and Completion Message

![Backup Screen and Completion Message](screenshots/backup-screen-and-completion-message.PNG)

### Backup History

![Backup History](screenshots/backup-history-display-screen.PNG)

### Restore Screen and Confirmation

![Restore Screen and Confirmation](screenshots/restore-screen-and-confirmation-popup.PNG)

---

## 4. Project Title

# AWS S3 Backup & Restore Manager

**Project 019**

---

## 5. Project Overview

AWS S3 Backup & Restore Manager is a Python desktop application for backing up local files and directories to Amazon S3 and restoring previously completed backups to a local destination.

The application separates the desktop interface from the backup, restore, persistence, and verification layers. Backup metadata and file-level information are maintained in a local SQLite database.

### Purpose

- Back up local files and directories to Amazon S3.
- Maintain structured metadata for backup operations.
- Review previously completed backups.
- Restore completed backups to a local destination.
- Verify restored file integrity.

### Problem Solved

The application provides a structured workflow for storing local files in Amazon S3 while maintaining a local record of backup operations, file-level results, S3 object information, and restore information.

### Typical Use Cases

- Backing up an individual file.
- Backing up a complete directory.
- Reviewing backup history.
- Restoring a completed backup.
- Restoring an available S3 object version.
- Verifying restored files using SHA-256 hashes.
- Inspecting database and backup information during testing.

---

## 6. Features

### Backup

- File-level backup to Amazon S3.
- Directory-level backup to Amazon S3.
- Recursive directory processing.
- S3 bucket and prefix configuration.
- Backup request validation.
- File-level upload status tracking.
- S3 object version ID capture when available.
- S3 ETag capture when available.
- Backup execution status tracking.
- File count and byte-count tracking.

### Backup History

- SQLite-based backup history.
- Retrieval of stored backup metadata.
- Backup-level status information.
- File-level backup information.
- Source path and S3 destination information.

### Restore

- Restore previously completed backups.
- Restore to a selected local destination.
- S3 object download.
- Restore using an S3 object version when available.
- Restore validation.
- Restore status and file-count reporting.

### Integrity & Verification

- SHA-256 calculation for backed-up files.
- SHA-256 persistence in backup metadata.
- SHA-256 verification after restoration.
- File-size verification.
- Detection of SHA-256 mismatches.
- Rejection of restored files when integrity verification fails.

### Application Support

- S3 connectivity verification.
- SQLite database integrity checking.
- Execution logging.
- Execution checkpoint reporting.
- Database inspection through `checkdb.py`.

---

## 7. Technology Stack

| **Technology** | **Usage** |
| -------------- | --------- |
| Python | Primary application language |
| Tkinter | Desktop graphical user interface |
| Amazon S3 | Cloud backup and restore storage |
| boto3 | AWS S3 integration |
| SQLite | Local backup metadata persistence |
| pathlib | Filesystem and path handling |
| hashlib | SHA-256 integrity processing |
| PyInstaller | Executable packaging |
| Git | Source control |
| GitHub | Repository and release management |

---

## 8. Project Structure

```text
AWS S3 Backup and Restore Manager/
│
├── .github/
├── .gitignore
├── .vscode/
├── checkdb.py
├── LICENSE
├── main.py
├── pyproject.toml
├── README.md
├── requirements.txt
│
├── assets/
│   ├── fonts/
│   ├── icons/
│   ├── images/
│   └── templates/
│
├── data/
│   ├── backup_manager.db
│   ├── input/
│   ├── output/
│   └── samples/
│
├── docs/
│   └── UserGuide.md
│
├── logs/
│   └── execution_report.txt
│
├── releases/
│   ├── latest/
│   ├── v1.0/
│   └── v1.1/
│
├── screenshots/
│   ├── backup-history-display-screen.PNG
│   ├── backup-screen-and-completion-message.PNG
│   ├── homescreen-and-s3connection-confirmation.PNG
│   ├── poster.png
│   └── restore-screen-and-confirmation-popup.PNG
│
├── src/
│   ├── config.py
│   │
│   ├── core/
│   │   ├── backup/
│   │   │   ├── backup_engine.py
│   │   │   └── backup_validator.py
│   │   │
│   │   ├── history/
│   │   │   └── backup_history.py
│   │   │
│   │   ├── restore/
│   │   │   ├── restore_engine.py
│   │   │   ├── restore_history.py
│   │   │   └── restore_validator.py
│   │   │
│   │   └── verification/
│   │       └── verification_engine.py
│   │
│   ├── models/
│   │   ├── backup_file_model.py
│   │   ├── backup_model.py
│   │   ├── restore_model.py
│   │   └── verification_model.py
│   │
│   ├── services/
│   │   ├── database_service.py
│   │   ├── file_integrity_service.py
│   │   ├── file_service.py
│   │   ├── logging_service.py
│   │   ├── restore_verification_service.py
│   │   ├── s3_restore_service.py
│   │   ├── s3_service.py
│   │   └── s3_verification_service.py
│   │
│   ├── ui/
│   │   ├── backup_panel.py
│   │   ├── history_panel.py
│   │   └── settings_panel.py
│   │
│   └── utils/
│
└── tests/
```

> Generated `__pycache__` directories and `.pyc` files are omitted from the documented structure because they are Python runtime artifacts and are excluded from source control.

---

## 9. Module Overview

The application is organized into separate layers for the user interface, core workflow orchestration, data models, external services, and configuration.

| **Module** | **Responsibility** |
| ---------- | ------------------ |
| `src/ui/` | Desktop user interface for backup, history, and settings operations. |
| `src/core/backup/` | Backup workflow orchestration and backup validation. |
| `src/core/history/` | Access to stored backup history. |
| `src/core/restore/` | Restore workflow orchestration, restore metadata retrieval, and validation. |
| `src/core/verification/` | Verification workflow coordination. |
| `src/services/` | SQLite, Amazon S3, filesystem, logging, and integrity services. |
| `src/models/` | Backup, backup-file, restore, and verification data models. |
| `src/config.py` | Application configuration. |
| `src/utils/` | Reserved location for shared utilities. |

### Backup Architecture

```text
Local File / Directory
        │
        ▼
Backup Validation
        │
        ▼
File Metadata Collection
        │
        ▼
Backup Engine
        │
        ▼
SHA-256 Integrity Calculation
        │
        ▼
Amazon S3 Upload
        │
        ▼
SQLite Metadata Persistence
        │
        ▼
Backup Result
```

### Restore Architecture

```text
Completed Backup
        │
        ▼
Restore Validation
        │
        ▼
Backup Metadata Retrieval
        │
        ▼
S3 Object Download
        │
        ▼
Local Restore
        │
        ▼
File Size Verification
        │
        ▼
SHA-256 Verification
        │
        ▼
Restore Result
```

---

## 10. Source Code Overview

| **Source File** | **Purpose** | **Dependencies** |
| --------------- | ----------- | ---------------- |
| `main.py` | Application entry point. Initializes configuration, logging, database, S3 services, backup/restore workflows, and the desktop application. | Tkinter, internal `src` modules |
| `checkdb.py` | Command-line utility for checking SQLite integrity and displaying backup and file-level records. | sqlite3, pathlib |
| `src/config.py` | Provides application configuration and runtime settings. | Python standard library |
| `src/core/backup/backup_engine.py` | Coordinates validation, metadata collection, S3 upload, SHA-256 processing, and backup persistence. | datetime, pathlib, internal models/services |
| `src/core/backup/backup_validator.py` | Validates backup requests and file-processing requirements. | pathlib |
| `src/core/history/backup_history.py` | Provides access to stored backup history and metadata. | Internal database service |
| `src/core/restore/restore_engine.py` | Coordinates restoration of completed backups to local destinations and performs restore verification. | datetime, pathlib, internal restore/models/services |
| `src/core/restore/restore_history.py` | Retrieves backup and file metadata required by the restore workflow. | Internal database service |
| `src/core/restore/restore_validator.py` | Validates restore requests, backup identifiers, destinations, and backup-file requirements. | pathlib |
| `src/core/verification/verification_engine.py` | Coordinates verification-related processing. | Internal verification models/services |
| `src/models/backup_file_model.py` | Represents an individual backup file and its upload metadata. | dataclasses, datetime |
| `src/models/backup_model.py` | Represents a backup operation and its execution results. | dataclasses, datetime |
| `src/models/restore_model.py` | Represents a restore operation and its results. | dataclasses, datetime |
| `src/models/verification_model.py` | Represents verification-related data and results. | dataclasses |
| `src/services/database_service.py` | Provides SQLite persistence and retrieval of backup and backup-file records. | sqlite3, pathlib |
| `src/services/file_integrity_service.py` | Calculates file integrity information, including SHA-256 hashes. | hashlib, pathlib |
| `src/services/file_service.py` | Validates local sources and collects file metadata. | pathlib |
| `src/services/logging_service.py` | Records execution status, checkpoints, errors, timestamps, and execution reports. | datetime, pathlib |
| `src/services/restore_verification_service.py` | Verifies restored files using file existence, size, and SHA-256 checks. | pathlib, internal integrity service |
| `src/services/s3_restore_service.py` | Downloads S3 objects to local destinations and supports S3 object version restoration. | boto3, botocore, pathlib |
| `src/services/s3_service.py` | Provides Amazon S3 upload operations. | boto3, botocore, pathlib |
| `src/services/s3_verification_service.py` | Provides verification operations associated with Amazon S3 objects. | boto3, botocore |
| `src/ui/backup_panel.py` | Desktop interface for selecting sources, configuring destinations, and executing backups. | Tkinter, internal core/services |
| `src/ui/history_panel.py` | Desktop interface for displaying backup history. | Tkinter, internal history/services |
| `src/ui/settings_panel.py` | Desktop interface for application and S3 configuration. | Tkinter, internal configuration/services |

The repository tree contains no additional `.py` files under `src/utils/` or `tests/`.

---

## 11. How to Run

### Prerequisites

- Python 3.x
- AWS account
- Amazon S3 bucket
- AWS credentials with the required S3 permissions
- Python packages listed in `requirements.txt`

### 1. Clone the Repository

```powershell
git clone <repository-url>
cd "AWS S3 Backup and Restore Manager"
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Virtual Environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure AWS Credentials

Configure AWS credentials using the standard AWS credential configuration supported by `boto3`.

Do not store AWS access keys, secret keys, or other credentials in the repository.

### 6. Configure S3 Settings

Provide the required S3 configuration through the application's settings:

```text
S3 Bucket
S3 Prefix
```

### 7. Run the Application

```powershell
python main.py
```

### 8. Inspect the Database

The project includes a database inspection utility:

```powershell
python checkdb.py
```

`checkdb.py` reports database integrity and stored backup information, including backup IDs, source paths, S3 destinations, file counts, file sizes, upload status, SHA-256 values where available, S3 version IDs, ETags, and timestamps.

The local SQLite database is stored at:

```text
data/backup_manager.db
```

---

## 12. How to Build

The application can be packaged as a Windows executable using PyInstaller.

### Install PyInstaller

```powershell
pip install pyinstaller
```

### Build the Executable

From the project root:

```powershell
pyinstaller --onefile --windowed main.py
```

### Output Location

PyInstaller generates the executable under:

```text
dist/
```

The expected executable is:

```text
dist/main.exe
```

Release artifacts can be organized under:

```text
releases/
├── latest/
├── v1.0/
└── v1.1/
```

---

## 13. Version

| **Property** | **Value** |
| ------------ | --------- |
| Current Version | `0.1.0` |
| Release Date | `2026-08-14` |
| Status | Active Development |

The recorded execution report identifies the application version as `0.1.0` and records a successful execution status, including successful application initialization and S3 bucket connectivity verification.

---

## 14. Development Workflow

```text
Requirements
     ↓
Architecture & Design
     ↓
Module Design
     ↓
Implementation
     ↓
Functional Testing
     ↓
AWS S3 Integration Testing
     ↓
Database Verification
     ↓
Backup / Restore Verification
     ↓
Integrity Verification
     ↓
Executable Build
     ↓
Release Packaging
     ↓
GitHub Commit
     ↓
GitHub Release
```

The project is developed incrementally by implementing and testing individual functional areas before progressing to the next stage.

Testing includes:

- Application execution checks.
- S3 connectivity verification.
- Backup execution testing.
- Restore execution testing.
- SQLite database integrity checks.
- File-level SHA-256 verification.
- Integrity mismatch testing.
- Executable packaging verification.

---

## 15. License

This project is distributed under the license specified in the repository's `LICENSE` file.

See [`LICENSE`](LICENSE) for the complete license terms.
