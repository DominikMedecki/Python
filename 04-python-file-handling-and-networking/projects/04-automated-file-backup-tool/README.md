# Automated File Backup Tool – Version 1.0

A Python command-line utility for creating local directory backups and viewing existing backup folders.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md)

## Overview

**Application area:** IT support, file management and backup automation.

Version 1.0 copies a selected source folder into a dedicated destination while preserving its structure. It stages the copy in a temporary directory, validates paths and records successful operations and file-operation errors.

## Features

- Create and view local backups through a menu.
- Reject blank paths, invalid sources and destinations inside the source.
- Prevent overwriting an existing backup in normal single-instance use.
- Stage copies in a temporary folder and clean up after copy errors.
- Preserve symbolic links when copying.
- Display directory names and modification timestamps.
- Record successful copies and file-operation errors in `backup.log`.

## Program flow

```mermaid
flowchart TD
    A["Start"] --> B["Main menu"]
    B --> C{"Selection"}
    C -->|Create| D["Validate paths"]
    D -->|Valid| E["Stage directory copy"]
    E --> F{"Copy successful?"}
    F -->|Yes| G["Rename and log success"]
    F -->|No| H["Clean up and log error"]
    D -->|Invalid| I["Display error"]
    C -->|View| J["List backup folders"]
    G --> B
    H --> B
    I --> B
    J --> B
    C -->|Exit| K["End"]
```

## Python techniques

### Path management with pathlib

```python
source = Path(source_input).resolve()
destination = Path(destination_input).resolve()
backup_path = destination / source.name
```

`Path` represents a filesystem path. `resolve()` produces an absolute path and resolves symbolic links and relative components. `source.name` retrieves the final folder name, and the division operator joins path components.

| Method or property | Purpose |
|---|---|
| `is_dir()` | Check whether a path is a directory |
| `exists()` | Check whether a path exists |
| `is_symlink()` | Identify symbolic links, including dangling links |
| `parents` | Access ancestor paths for recursive backup prevention |
| `iterdir()` | Iterate over immediate directory contents |
| `stat().st_mtime` | Retrieve the last modification timestamp |

### Creating directories

```python
destination.mkdir(parents=True, exist_ok=True)
```

Python's `mkdir()` performs the same basic operation as the `mkdir` command in Command Prompt or PowerShell. It creates a directory. `parents=True` creates missing parent directories, while `exist_ok=True` allows an existing directory to be reused. An existing file at that location still causes an error.

### Copying and staging

```python
with tempfile.TemporaryDirectory(prefix=".backup-", dir=destination) as temporary_directory:
    staged_backup = Path(temporary_directory) / source.name
    shutil.copytree(source, staged_backup, symlinks=True)
    staged_backup.rename(backup_path)
```

`TemporaryDirectory` manages a short-lived workspace. `copytree()` recursively copies the directory structure. With `symlinks=True`, symbolic links are preserved as links. After a successful copy, `rename()` moves the staged directory into its final location. The context manager cleans up the temporary folder when the block ends, including when a copy raises an exception.

### Logging

```python
logging.basicConfig(
    filename="backup.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
```

| Setting | Purpose |
|---|---|
| `filename` | Writes log messages to a file in the working directory |
| `level=logging.INFO` | Records INFO and higher-severity messages |
| `%(asctime)s` | Automatically adds the time of the log entry |
| `%(levelname)s` | Includes its severity |
| `%(message)s` | Includes the message supplied by the program |

`logging.info()` records a successful backup and `logging.error()` records an operation failure. Unlike console messages printed with `print()`, file-based logs remain available after the program exits. By default, the handler appends to the existing log file.

Illustrative log entries:

```text
2026-12-03 16:20:15 - INFO - Backup created from Source to Backups/Source
2026-12-03 16:21:02 - ERROR - Error creating backup: Permission denied
```

### Viewing backups and formatting timestamps

A list comprehension filters immediate child directories, excluding temporary folders whose names start with `.backup-`. The `datetime.fromtimestamp()` method converts filesystem modification time into a date and time, and `strftime()` formats it for display.

## Getting started

Requires Python 3 and the standard library only.

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/04-python-file-handling-and-networking/projects/04-automated-file-backup-tool
python backup_v1.py
```

Use sample files and a dedicated backup destination. Choose option 1 to create a backup or option 2 to list existing folders.

## Testing and development

### Initial functional tests

| ID | Test | Observed behavior | Result |
|---|---|---|---|
| T01 | Valid source and destination | Copied file contents verified | Pass |
| T02 | Missing source | Error displayed | Pass |
| T03 | File as source | Rejected | Pass |
| T04 | Blank paths | Rejected | Pass |
| T05 | Destination inside source | Rejected | Pass |
| T06 | Destination equal to source | Rejected | Pass |
| T07 | Existing backup | Existing copy preserved after source changed | Pass |
| T08 | Empty source | Empty backup created | Pass |
| T09 | Destination is a file | Error displayed | Pass |
| T10 | View existing backups | Menu option 2 crashed | Fail |
| T11 | View empty destination | Menu option 2 crashed | Fail |
| T12 | View missing destination | Menu option 2 crashed | Fail |
| T13 | Inspect log | Successful backup recorded | Pass |
| T14 | Simulated copy failure | Error logged, partial copy removed and retry succeeded | Pass |

### Defect investigation

Option 2 called `view_backups()` before that function was defined in the tested program, causing a `NameError`. The missing function was implemented to validate the destination, list directories and display their modification times.

### Retesting

| ID | Observed behavior | Result |
|---|---|---|
| T10 | Displayed both backup names and timestamps | Pass |
| T11 | Displayed no backups found for an empty destination | Pass |
| T12 | Displayed an error and returned to the menu | Pass |

Initial results: **11 passed, 3 failed.** Final developer-reported results: **14/14 passed** after retesting.

Tests were performed in a temporary directory and included a simulated copy failure to verify cleanup and retry behavior.

## Limitations and future improvements

- Version 1.0 uses the original source folder name and supports one backup per source name per destination.
- The listing includes ordinary directories in the destination and displays filesystem modification time rather than a dedicated backup creation date.
- Simultaneous backup processes are not supported. Symlinks may point outside the backup and linked contents are not necessarily copied.
- Version 2.0 will introduce timestamped backup names, file counts, backup sizes and execution timing.

---

**Author:** Dominik Medecki  
**Status:** Version 1.0 complete  
[Source code](backup_v1.py)
