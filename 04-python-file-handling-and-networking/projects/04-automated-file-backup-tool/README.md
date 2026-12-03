# Automated File Backup Tool – Versions 1.0 and 2.0

A Python command-line utility for creating local directory backups and viewing existing backup folders.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md)

## Overview

**Application area:** IT support, file management and backup automation.

Version 1.0 copies a selected source folder into a dedicated destination while preserving its structure. It stages the copy in a temporary directory, validates paths and records successful operations and file-operation errors.

## Version 1.0 features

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
python backup_v2.py
# Run the original version with: python backup_v1.py
```

Use sample files and a dedicated backup destination. Choose option 1 to create a backup, option 2 to list existing folders or option 3 in v2.0 to view saved history.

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

## Version 2.0 – Backup management

- Unique timestamped folder names allow repeated backups of the same source.
- Recursive file and subdirectory counts, total size in bytes and elapsed time.
- Persistent JSON backup history and detailed logging.
- History saves use a staged JSON file and replacement to preserve previously saved data if writing fails.

### New techniques

| Technique | Purpose |
|---|---|
| `strftime("%Y-%m-%d_%H-%M-%S-%f")` | Generate timestamped names with microsecond precision |
| `Path.rglob("*")` | Recursively enumerate backup contents |
| `stat().st_size` | Read file size in bytes |
| Tuple unpacking | Receive file count, directory count and size from a function |
| `time.perf_counter()` | Measure elapsed time |
| `json.load()` and `json.dump()` | Read and write persistent history |
| `Path.replace()` | Publish the staged JSON history |

### Example backup summary

```text
=============== BACKUP SUMMARY ===============
Files copied: 3
Subdirectories copied: 2
Total size: 1.50 MiB
Execution time: 0.02 seconds
================================================
```

### Version 2.0 functional testing

| ID | Observed result | Initial result |
|---|---|---|
| T15 | Two unique timestamped folders created | Pass |
| T16 | Counted three files | Pass |
| T17 | Counted two nested subdirectories | Pass |
| T18 | Recorded 1,572,867 bytes and displayed 1.50 MiB | Pass |
| T19 | Empty folder reported zero files and bytes | Pass |
| T20 | Displayed 0.02 seconds consistent with saved elapsed time | Pass |
| T21 | First backup created JSON history with one record | Pass |
| T22 | Second backup appended a record | Pass |
| T23 | Fresh run displayed both earlier backups | Pass |
| T24 | Missing history returned silently to the menu | Fail |
| T25 | Invalid JSON produced an error and normal exit | Pass |
| T26 | Simulated copy failure preserved existing history | Pass |

### Defect resolution and retesting

T24 revealed that the history viewer needed explicit handling for a missing file.

```python
if not history_file.exists():
    print("No backup history found.")
    return
```

T24 passed on retest, and T23 also passed after restarting with an existing history file.

### Regression testing

The reconstructed v2.0 release was checked in an isolated temporary directory with scripted inputs and a simulated copy failure. All 14 original test scenarios passed, including T07 adapted to verify a second timestamped folder while preserving the original backup. Additional scripted checks covered T15–T26, including the history viewer, statistics, missing/corrupt JSON and simulated failure.

| Testing phase | Passed | Failed |
|---|---:|---:|
| Version 1.0 initial | 11 | 3 |
| Version 1.0 final | 14 | 0 |
| Version 2.0 initial | 11 | 1 |
| Version 2.0 final | 12 | 0 |
| Version 2.0 regression checks | 14 | 0 |

## Limitations and future improvements

- Version 1.0 uses the original source folder name and supports one backup per source name per destination.
- The listing includes ordinary directories in the destination and displays filesystem modification time rather than a dedicated backup creation date.
- Simultaneous backup processes are not supported. Symlinks may point outside the backup and linked contents are not necessarily copied.
- The history file and log are stored in the working directory. History records describe successful copies and can remain after a backup folder is moved or deleted.
- Consider adding backup verification and restoration in a future version.

---

**Author:** Dominik Medecki  
**Status:** Version 2.0 complete  
[Version 1.0 source](backup_v1.py) · [Version 2.0 source](backup_v2.py)
