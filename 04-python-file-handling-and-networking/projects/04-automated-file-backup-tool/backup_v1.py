from pathlib import Path
import shutil
import datetime
import logging
import tempfile

logging.basicConfig(
    filename="backup.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():
    while True:
        print("====================================================")
        print("               AUTOMATED BACKUP TOOL")
        print("====================================================")
        print("1. Create a backup")
        print("2. View previous backups")
        print("3. Exit")
        print("====================================================")
        print("Please select an option (1-3): ")

        user_input = input().strip()
        if user_input == "1":
            create_backup()
        elif user_input == "2":
            view_backups()
        elif user_input == "3":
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

        backup_path = destination / source.name
        if backup_path.exists() or backup_path.is_symlink():
            print(f"Backup already exists at {backup_path}.")
            return

        destination.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".backup-", dir=destination) as temporary_directory:
            staged_backup = Path(temporary_directory) / source.name
            shutil.copytree(source, staged_backup, symlinks=True)
            staged_backup.rename(backup_path)

        logging.info(f"Backup created from {source} to {backup_path}")
        print(f"Backup created successfully at {backup_path}.")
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


if __name__ == "__main__":
    main()
