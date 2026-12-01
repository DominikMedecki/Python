import sys
import ipaddress
from pathlib import Path
from datetime import datetime

LOG_FILE = Path(__file__).with_name("network_logs.txt")
DETECTION_THRESHOLD = 3

try:
    with LOG_FILE.open("r", encoding="utf-8") as file:
        network_logs = [log.strip() for log in file]
except (OSError, UnicodeError) as error:
    print(f"Unable to read network log file: {error}")
    sys.exit(1)

failed_attempts = {}
unique_ips = set()
successful_count = 0
failed_count = 0
invalid_count = 0

for log in network_logs:
    if not log:
        continue

    parts = log.split(" - ")
    if len(parts) != 3:
        invalid_count += 1
        continue

    ip_address, status, timestamp = parts
    try:
        ipaddress.IPv4Address(ip_address)
        datetime.strptime(timestamp, "%H:%M")
    except ValueError:
        invalid_count += 1
        continue

    if status not in ("SUCCESS", "FAILED"):
        invalid_count += 1
        continue

    unique_ips.add(ip_address)
    if status == "FAILED":
        failed_count += 1
        failed_attempts[ip_address] = failed_attempts.get(ip_address, 0) + 1
    else:
        successful_count += 1

suspicious_count = sum(1 for count in failed_attempts.values() if count >= DETECTION_THRESHOLD)

print("============================")
print("    Network Log Analyser")
print("============================")
print("Total logs:              ", successful_count + failed_count)
print("Successful logs:         ", successful_count)
print("Failed logs:             ", failed_count)
print("Unique IP addresses:     ", len(unique_ips))
print("Suspicious IP addresses: ", suspicious_count)
print("Invalid log records:     ", invalid_count)

if suspicious_count:
    print("============================")
    print("    SUSPICIOUS ACTIVITY")
    print("============================")
    for ip_address, count in failed_attempts.items():
        if count >= DETECTION_THRESHOLD:
            print(f"IP: {ip_address}")
            print(f"Failed Attempts: {count}")
            print("Status: SUSPICIOUS")
else:
    print("No repeated failed login activity flagged.")
