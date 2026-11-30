import sys

try:
    with open(r"C:\Python\Project 04– Network Log Analyser\network_logs.txt", "r") as file:
        network_logs = [log.strip() for log in file.readlines()]
except (FileNotFoundError, OSError) as error:
    print(f"Unable to read network log file: {error}")
    sys.exit("Network Log Analyser terminated.")


failed_attempts = {}

unique_ips = set(log.split(" - ")[0] for log in network_logs)
detection_status = "SUSPICIOUS"

for log_parts in network_logs:
    if "FAILED" in log_parts:
        ip_address = log_parts.split(" - ")[0]
        failed_attempts[ip_address] = failed_attempts.get(ip_address, 0) + 1


successful_logs = [log for log in network_logs if "SUCCESS" in log]
failed_logs = [log for log in network_logs if "FAILED" in log]

suspicious_count = 0

for ipaddress, count in failed_attempts.items():
    if count >= 3:
        suspicious_count += 1

print("============================")
print("    Network Log Analyser")
print("============================")

print("Total logs:              ", len(network_logs))
print("Successful logs:         ", len(successful_logs))
print("Failed logs:             ", len(failed_logs))
print("Unique IP addresses:     ", len(unique_ips))
print("Suspicious IP addresses: ", suspicious_count)

if failed_attempts:
    for ipaddress, count in failed_attempts.items():
        if count >= 3:
            print("============================")
            print("    SUSPICIOUS ACTIVITY")
            print("============================")
            print(f"IP: {ipaddress}")
            print(f"Failed Attempts: {count}")
            print(f"Status: {detection_status}")
