# Network Log Analyser

A Python command-line utility that reads a supplied sample authentication log and summarises successful and failed login events for educational SOC analysis.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#network-log-analyser)

## Overview

**Application area:** Defensive security monitoring and authentication event analysis.

## Features

- Read the included text file from the project directory.
- Count valid authentication events and unique IPv4 addresses.
- Summarise repeated failed-login activity.
- Skip blank lines and count malformed records separately.
- Handle unreadable or missing files.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| File handling and `pathlib` | Read a portable local file. |
| Dictionaries and sets | Count failed events and unique addresses. |
| String processing | Parse structured records. |
| IPv4 and timestamp validation | Reject malformed records. |
| Reporting | Summarise authentication activity. |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

From a terminal, clone the repository and run the project:

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/02-python-logic-and-data-structures/projects/02-network-log-analyser
python main.py
```

On systems where Python 3 is invoked as `python3`, use `python3 main.py`.

## Example usage

Output from the included [sample log](network_logs.txt).

```text
============================
    Network Log Analyser
============================
Total logs:               6
Successful logs:          2
Failed logs:              4
Unique IP addresses:      2
Suspicious IP addresses:  1
Invalid log records:      0
============================
    SUSPICIOUS ACTIVITY
============================
IP: 192.168.1.25
Failed Attempts: 4
Status: SUSPICIOUS
```

Run the tool with the supplied sample to reproduce the report above. Blank lines are ignored and malformed records are counted separately.

## How it works

The included `network_logs.txt` contains fictional records in the format `192.168.1.10 - SUCCESS - 10:30`. Each valid line contains an IPv4 address, a status of SUCCESS or FAILED and an HH:MM timestamp. The report counts accepted events and groups failed events by address.

## Limitations

This is a simplified offline educational analysis of a sample dataset. The report uses a fixed demonstration criterion, and a flagged address is an indicator requiring further review. The log format is specific to this project.

## What I learned

I practised reading external files, organising authentication events with dictionaries and sets, and producing a concise report relevant to defensive security analysis.

## Future improvements

- Separate loading, validation and reporting into functions.
- Add automated checks for sample files and invalid records.

---

**Author:** Dominik Medecki  
**Status:** Fundamentals project, version 1.0  
[Source code](main.py)
