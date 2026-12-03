from pathlib import Path
import shutil
import datetime
import logging
import tempfile
import time
import json

logging.basicConfig(
    filename="backup.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():
    while True:
        print("====================================================")
        print("               AUTOMATED BACKUP TOOL V2.0")
        print("====================================================")
        print("1. Create a backup")
        print("2. View previous backups")
        print("3. View backup history")
        print("4. Exit")
        print("====================================================")
        print("Please select an option (1-4): ")

        user_input = input().strip()
        if user_input == "1":
            create_backup()
        elif user_input == "2":
            view_backups()
        elif user_input == "3":
            view_backup_history()
        elif user_input == "4":
            print("Exiting the program.")
            break
        else:
            print("Invalid option. Please try again.")


def create_backup():
    source_input = input("Enter the source directory path: ").strip()
    destination_input = input("Enter the destination directory path: ").strip()
    if not source_input or not destination_input:
        print("Both directory paths are required.")
        return

    try:
        source = Path(source_input).resolve()
        destination = Path(destination_input).resolve()
        if not source.is_dir():
            print("Source directory does not exist or is not a directory.")
            return
        if not source.name:
            print("Choose a source folder inside the drive root.")
            return
        if destination == source or source in destination.parents:
            print("Destination directory cannot be the same as the source or a subdirectory of the source.")
            return

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        backup_path = destination / f"{source.name}_{timestamp}"
        if backup_path.exists() or backup_path.is_symlink():
            print(f"Backup already exists at {backup_path}.")
            return

        destination.mkdir(parents=True, exist_ok=True)
        start_time = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix=".backup-", dir=destination) as temporary_directory:
            staged_backup = Path(temporary_directory) / source.name
            shutil.copytree(source, staged_backup, symlinks=True)
            file_count, directory_count, total_size = calculate_backup_stats(staged_backup)
            staged_backup.rename(backup_path)

        execution_time = time.perf_counter() - start_time
        record = {
            "source": str(source),
            "backup_path": str(backup_path),
            "timestamp": timestamp,
            "file_count": file_count,
            "directory_count": directory_count,
            "total_size": total_size,
            "execution_time": execution_time
        }
        save_backup_history(record)
        logging.info(
            f"Backup created from {source} to {backup_path} | "
            f"Files: {file_count} | Size: {total_size} bytes | "
            f"Duration: {execution_time:.2f} seconds"
        )
        print(f"Backup created successfully at {backup_path}.")
        print("=============== BACKUP SUMMARY ===============")
        print(f"Backup location: {backup_path}")
        print(f"Backup timestamp: {timestamp}")
        print(f"Files copied: {file_count}")
        print(f"Subdirectories copied: {directory_count}")
        print(f"Total size: {total_size / (1024 ** 2):.2f} MiB")
        print(f"Execution time: {execution_time:.2f} seconds")
        print("================================================")
    except (OSError, RuntimeError) as error:
        logging.error(f"Error creating backup: {error}")
        print(f"Error creating backup: {error}")


def view_backups():
    destination_input = input("Enter the destination directory path to view backups: ").strip()
    if not destination_input:
        print("Destination directory path is required.")
        return

    try:
        destination = Path(destination_input).resolve()
        if not destination.is_dir():
            print("Destination directory does not exist or is not a directory.")
            return

        backups = [item for item in destination.iterdir() if item.is_dir() and not item.name.startswith(".backup-")]
        if not backups:
            print("No backups found in the specified destination.")
            return

        print("Previous Backups:")
        for backup in backups:
            backup_time = datetime.datetime.fromtimestamp(backup.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            print(f"- {backup.name} (Last modified: {backup_time})")
    except OSError as error:
        logging.error(f"Error viewing backups: {error}")
        print(f"Error viewing backups: {error}")


def calculate_backup_stats(backup_path):
    file_count = 0
    directory_count = 0
    total_size = 0

    for item in backup_path.rglob("*"):
        if item.is_symlink():
            continue
        if item.is_file():
            file_count += 1
            total_size += item.stat().st_size
        elif item.is_dir():
            directory_count += 1

    return file_count, directory_count, total_size


def save_backup_history(record):
    history_file = Path("backup_history.json")
    try:
        if history_file.exists():
            with open(history_file, "r", encoding="utf-8") as file:
                history = json.load(file)
        else:
            history = []

        if not isinstance(history, list):
            raise ValueError("Backup history must contain a list of records.")
        history.append(record)

        with tempfile.TemporaryDirectory(dir=history_file.parent) as temp_dir:
            staged_history = Path(temp_dir) / history_file.name
            with open(staged_history, "w", encoding="utf-8") as file:
                json.dump(history, file, indent=4)
            staged_history.replace(history_file)

    except (OSError, ValueError) as error:
        logging.error(f"Error saving backup history: {error}")
        print(f"Backup created, but history could not be saved: {error}")


def view_backup_history():
    history_file = Path("backup_history.json")
    if not history_file.exists():
        print("No backup history found.")
        return

    try:
        with open(history_file, "r", encoding="utf-8") as file:
            history = json.load(file)
        if not isinstance(history, list):
            raise ValueError("Backup history must contain a list of records.")
        if not history:
            print("No backup history found.")
            return

        print("Backup History:")
        for record in history:
            print(f"- Source: {record['source']}")
            print(f"  Backup Path: {record['backup_path']}")
            print(f"  Timestamp: {record['timestamp']}")
            print(f"  Files Copied: {record['file_count']}")
            print(f"  Subdirectories Copied: {record['directory_count']}")
            print(f"  Total Size: {record['total_size'] / (1024 ** 2):.2f} MiB")
            print(f"  Execution Time: {record['execution_time']:.2f} seconds")
            print("----------------------------------------------------")
    except (OSError, ValueError, KeyError, TypeError) as error:
        logging.error(f"Error reading backup history: {error}")
        print(f"Error reading backup history: {error}")


if __name__ == "__main__":
    main()
