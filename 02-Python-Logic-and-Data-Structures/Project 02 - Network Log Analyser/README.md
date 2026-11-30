# Network Log Analyser

A Python-based cybersecurity project designed to analyse network authentication logs, identify failed login attempts and detect potentially suspicious IP addresses.

This project was developed as part of my Python learning journey, with a focus on applying Python fundamentals and data structures to practical cybersecurity scenarios.

## Project Overview

The Network Log Analyser processes authentication logs containing IP addresses, login statuses and timestamps.

It identifies repeated failed login attempts and flags IP addresses that exceed a configurable detection threshold.

## Features

- Reads authentication logs from an external `.txt` file.
- Counts total authentication events.
- Separates successful and failed login attempts.
- Identifies unique IP addresses.
- Tracks failed login attempts per IP address.
- Detects suspicious IP addresses based on a configurable threshold.
- Generates a summary report.
- Handles missing or inaccessible log files using exception handling.

## Example Log Format

```text
192.168.1.10 - SUCCESS - 10:30
192.168.1.25 - FAILED - 10:31
192.168.1.25 - FAILED - 10:32
192.168.1.25 - FAILED - 10:33
```

## Example Output

```text
============================
    Network Log Analyser
============================
Total logs:               10
Successful logs:          4
Failed logs:              6
Unique IP addresses:      4
Suspicious IP addresses:  1

============================
    SUSPICIOUS ACTIVITY
============================
IP: 192.168.1.25
Failed Attempts: 3
Status: SUSPICIOUS
```

## Technologies Used

- Python 3
- File Handling
- Lists, Dictionaries and Sets
- List Comprehensions
- Exception Handling
- String Manipulation

## Project Structure

```text
Network Log Analyser/
│
├── main.py
├── network_logs.txt
└── README.md
```

## Development Roadmap

### Version 1.0 – Core Functionality

- Authentication log processing.
- Failed login tracking.
- Suspicious IP detection.
- Summary reporting.
- External log file support.
- Basic error handling.

### Version 2.0 – Modular Development

- Introduce reusable Python functions.
- Separate log loading, analysis and reporting.
- Improve code organisation.
- Improve input validation and error handling.

## Learning Objectives

This project demonstrates practical applications of Python fundamentals and introduces concepts used in cybersecurity log analysis and SOC operations.

Future development will focus on writing modular, maintainable Python applications.

---

**Status:** Version 1.0 completed.  
**Language:** Python
