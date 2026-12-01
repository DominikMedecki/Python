# Firewall Simulation

A Python command-line application that models firewall decisions for fictional network traffic. Developed as my first project focused on reusable functions, this application combines Python fundamentals with defensive networking concepts.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#firewall-simulation)

## Overview

**Application area:** IT support, network administration and cybersecurity fundamentals.

The application accepts manually entered traffic records, validates their fields, displays a simulated policy decision and maintains an activity history for the current session.

## Features

- Interactive menu with five options.
- IPv4 address, port and protocol validation.
- Firewall rules with optional source and destination IPv4 CIDR filters.
- Simulated ALLOW and DENY decisions.
- Activity logging and summary statistics.
- Retry loops that handle invalid input without ending the session.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| Functions, parameters and return values | Reuse input validation and organise the application |
| Lists and dictionaries | Store rules, traffic records and activity logs |
| Tuples | Define supported protocols |
| Conditional statements and loops | Navigate menus and process records |
| Exception handling | Handle invalid IPv4 addresses and numeric input |
| Generator expressions | Count recorded decisions |
| `ipaddress` | Validate IPv4 addresses and check whether they belong to configured networks |
| `main()` and `__name__` | Organise program execution |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/03-python-functions-and-modules/projects/01-firewall-simulation
python main.py
```

On systems where Python 3 is invoked as `python3`, use `python3 main.py`.

## Example usage

```text
1. Simulate network traffic
2. Display firewall rules
3. View activity logs
4. Display summary
5. Exit
```

The following example shows the summary after two fictional records have been processed.

```text
====================================================
               Firewall Summary
====================================================
Total Traffic Records: 2
Allowed Traffic: 1
Denied Traffic: 1
```

## How it works

The main menu delegates responsibilities to eleven functions. Each traffic record contains a source IPv4 address, destination IPv4 address, destination port and protocol. After validation, the application evaluates the record against its fictional policy, displays the result and stores the record in memory.

| Function | Responsibility |
|---|---|
| `main()` | Manage menu navigation |
| `get_ip()` | Collect and validate an IPv4 address |
| `get_port()` | Collect and validate an integer port |
| `get_protocol()` | Collect and validate a supported protocol |
| `get_traffic()` | Return a structured traffic record |
| `display_traffic()` | Display traffic information |
| `display_firewall_rules()` | Display the predefined policy |
| `evaluate_traffic()` | Return a simulated policy decision |
| `log_traffic()` | Store an activity record |
| `display_activity_logs()` | Display recorded activity |
| `display_summary()` | Report session totals |

### Configure a rule

Edit the rule dictionaries in `firewall_rules` in [main.py](main.py). Each rule matches a destination port and protocol. Add `source_cidr`, `destination_cidr`, or both to restrict the rule by IPv4 network. The rules menu displays `Any` for each omitted filter. The four built-in rules omit both filters.

For example, replace the built-in HTTPS rule with this dictionary to allow TCP traffic on port 443 from `192.0.2.0/24` to `198.51.100.0/24`.

```python
{
    "port": 443,
    "protocol": "TCP",
    "source_cidr": "192.0.2.0/24",
    "destination_cidr": "198.51.100.0/24",
    "action": "ALLOW",
}
```

All configured fields must match for a rule to apply. The simulator uses the first matching rule and returns `DENY` if no rule matches.

## Problems encountered and solutions

| Problem | Solution and lesson learned |
|---|---|
| Duplicated IP validation | Moved shared input and validation logic into a reusable function with a prompt parameter. |
| Rules referenced before being defined | Moved list construction below the dictionary definitions, learning how Python executes statements in order. |
| Ports stored as strings | Used integer values consistently so comparisons matched the traffic record data type. |
| Activity logs unavailable during the session | Moved the logging call inside the relevant menu branch so results were recorded immediately. |
| Duplicate logging and variables missing on early exit | Removed the extra logging call after the menu loop. |
| Invalid input terminated the application | Replaced exit calls with retry loops to preserve session state. |
| Port validation never returned | Moved the return statement inside the loop and used continue for invalid values. |

## Testing

Manual testing was completed by the author. Additional automated smoke checks reproduced the following results with fictional data.

| Test | Result |
|---|---|
| Invalid menu selection | Passed |
| Invalid IPv4 address and retry | Passed |
| Non-numeric and out-of-range ports | Passed |
| Unsupported protocol and lowercase input normalisation | Passed |
| Empty logs and summary | Passed |
| Recording both simulated decisions | Passed |
| Accurate activity totals | Passed |
| Clean exit | Passed |

## Limitations

This is an offline educational simulation. All input is manually entered. The source and destination IP addresses are validated and recorded. Records are stored in memory for the current session. No live network traffic is captured or filtered.

## What I learned

I developed my understanding of functions, parameters, return values, variable scope and how functions can call one another. I also learnt to trace how indentation affects execution, troubleshoot validation loops and manage structured records across different functions.

## Future improvements

- Organise related functions into modules.
- Introduce automated unit tests.
- Explore persistent storage for fictional activity records.

---

**Author:** Dominik Medecki  
**Status:** Completed – Version 1.0  
[Source code](main.py)
