import csv
from collections import Counter
from pathlib import Path

SAMPLE_FILE = Path(__file__).with_name("sample_inventory.csv")
REQUIRED_FIELDS = {"device", "port", "protocol", "status", "service"}


def load_inventory(file_path):
    records = []
    invalid_count = 0

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not REQUIRED_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("CSV file is missing required columns.")

        for row in reader:
            try:
                device = row["device"].strip()
                port = int(row["port"])
                protocol = row["protocol"].strip().upper()
                status = row["status"].strip().upper()
                service = row["service"].strip()

                if not device or not service:
                    raise ValueError("Required text field is empty.")
                if not 1 <= port <= 65535:
                    raise ValueError("Invalid port.")
                if protocol not in ("TCP", "UDP"):
                    raise ValueError("Invalid protocol.")
                if status not in ("OPEN", "CLOSED", "FILTERED"):
                    raise ValueError("Invalid status.")

            except (ValueError, TypeError, AttributeError):
                invalid_count += 1
                continue

            records.append({
                "device": device,
                "port": port,
                "protocol": protocol,
                "status": status,
                "service": service
            })

    return records, invalid_count


def display_summary(records, invalid_count):
    statuses = Counter(record["status"] for record in records)
    protocols = Counter(record["protocol"] for record in records)
    devices = {record["device"] for record in records}

    print("========== PORT INVENTORY SUMMARY ==========")
    print(f"Valid records:   {len(records)}")
    print(f"Invalid records: {invalid_count}")
    print(f"Unique devices:  {len(devices)}")

    print("\nRecorded status counts")
    for status in ("OPEN", "CLOSED", "FILTERED"):
        print(f"{status.title():10} {statuses[status]}")

    print("\nRecorded protocol counts")
    for protocol in ("TCP", "UDP"):
        print(f"{protocol:10} {protocols[protocol]}")


def main():
    print("Port Scanner v1.0 - Offline Inventory Analyser")
    file_name = input("CSV file path (Enter for sample): ").strip()
    file_path = Path(file_name).expanduser() if file_name else SAMPLE_FILE

    try:
        records, invalid_count = load_inventory(file_path)
    except (OSError, ValueError, UnicodeError, csv.Error) as error:
        print(f"Unable to read inventory: {error}")
        return 1

    display_summary(records, invalid_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
