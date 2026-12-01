# Port Scanner – v1.0

A Python command-line utility for reviewing saved port inventory records and summarising the recorded device, protocol and status information.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#port-inventory-analyser)

## Overview

**Application area:** IT administration and networking fundamentals.

The application processes a local CSV inventory. It validates records, reports malformed entries and produces an aggregate summary.

## Features

- Load a supplied CSV inventory or the included fictional sample.
- Validate port numbers, protocols and recorded statuses.
- Count valid and invalid records and unique devices.
- Display recorded status and protocol totals.
- Handle missing files and invalid CSV headers.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| Functions | Separate loading and reporting |
| CSV file handling | Read structured inventory records |
| Dictionaries and sets | Store records and count unique devices |
| `Counter` | Summarise recorded values |
| Exception handling | Handle invalid input and file errors |
| `pathlib` | Work with portable file paths |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/04-python-file-handling-and-networking/projects/01-port-scanner
python main.py
```

Press Enter at the file prompt to use the included [fictional sample inventory](sample_inventory.csv).

## Example output

```text
========== PORT INVENTORY SUMMARY ==========
Valid records:   4
Invalid records: 0
Unique devices:  2

Recorded status counts
Open       2
Closed     1
Filtered   1

Recorded protocol counts
TCP        3
UDP        1
```

## Limitations

This version analyses previously recorded inventory data offline. All sample records are fictional. It performs no network connections and does not determine the live state of a device.

## Testing

Smoke checks passed for the supplied sample, malformed records and missing files.

## Future improvements

- Export structured inventory summaries.
- Add unit tests for record validation.
- Separate file processing and reporting into modules.

---

**Author:** Dominik Medecki  
**Status:** Version 1.0  
[Source code](main.py)
