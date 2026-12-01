# Network Device Inventory

An interactive command-line inventory for manually maintaining network asset records and their operational status.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#network-device-inventory)

## Overview

**Application area:** IT support, network administration and asset management.

## Features

- Add, view, search, update and remove records.
- Record hostname, IPv4 address, device type and status.
- Reject empty or duplicate hostnames and invalid IPv4 addresses.
- Summarise online and offline device counts.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| Lists and dictionaries | Manage structured device records. |
| Tuples | Define permitted device types and statuses. |
| Loops and conditional logic | Implement menu navigation and search. |
| `ipaddress` | Validate IPv4 address syntax. |
| Exception handling | Handle invalid menu input. |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

From a terminal, clone the repository and run the project:

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/02-python-logic-and-data-structures/projects/01-network-device-inventory
python main.py
```

On systems where Python 3 is invoked as `python3`, use `python3 main.py`.

## Example usage

```text
1. Add a new device
2. View all devices
3. Search for a device
4. Update device status
5. Remove a device
6. View inventory summary
7. Exit
```

Try all four supported types (PC, Server, Router, Switch), a duplicate hostname, an invalid IPv4 address and an invalid menu choice.

## How it works

Choose a menu option to manage the inventory. For example, add hostname WEB-SERVER-01, IPv4 address 192.168.1.10, device type Server and status Online. Search for the hostname, then update its status to Offline. The summary will show one total device and one offline device.

## Limitations

Records are lost when the application exits. Status is manually entered. IPv4 syntax validation does not establish reachability; duplicate IP addresses are permitted.

## What I learned

I applied collections, loops and exception handling to an IT administration scenario, including record management and structured reporting.

## Future improvements

- Introduce reusable functions.
- Save and load records using JSON.
- Add filtering and fuller hostname validation.

---

**Author:** Dominik Medecki  
**Status:** Fundamentals project, version 1.0  
[Source code](main.py)
