# Network Device Inventory

A command-line Network Device Inventory application developed in Python. The program allows users to manage network devices, track their operational status, search existing records and view inventory statistics.

This project was developed to practise Python fundamentals, particularly control flow, data structures, input validation and exception handling.

## Features

- **Add Devices:** Register new network devices with a hostname, IPv4 address, device type and operational status.
- **View Inventory:** Display all registered devices and their information.
- **Search Devices:** Find devices using their hostname.
- **Update Device Status:** Change a device's status between Online and Offline.
- **Remove Devices:** Remove devices from the inventory.
- **Inventory Summary:** Display the total number of devices, including online and offline counts.
- **Input Validation:** Prevent empty hostnames, duplicate hostnames, invalid device types and invalid statuses.
- **IPv4 Validation:** Validate IPv4 addresses using Python's built-in `ipaddress` module.
- **Exception Handling:** Handle invalid menu input using `try` and `except`.

## Technologies & Concepts

**Language:** Python 3

**Modules:**
- `ipaddress` – IPv4 address validation.

**Python Concepts Practised:**

| Concept | Application |
|---|---|
| Variables and Data Types | Storing device information and program state |
| Lists | Maintaining the device inventory |
| Tuples | Defining permitted device types and statuses |
| Dictionaries | Storing individual device records |
| While Loops | Keeping the application running |
| For Loops | Iterating through inventory records |
| Conditional Statements | Controlling menu options and validation |
| Boolean Logic | Checking conditions and inventory states |
| String Methods | Normalising user input with `.strip()`, `.upper()` and `.capitalize()` |
| List Comprehensions | Checking for duplicate hostnames |
| Exception Handling | Handling invalid input with `try` and `except` |
| Built-in Functions | Using `len()` and `sum()` |
| Dictionary Manipulation | Updating and accessing device information |

## Getting Started

### Requirements

- Python 3.x
- No external packages required.

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/DominikMedecki/Python.git
   ```

2. Navigate to the project directory:

   ```bash
   cd "Python/02 – Control Flow and Data Structures/Projects/01 – Network Device Inventory"
   ```

3. Run the application:

   ```bash
   python main.py
   ```

## Application Menu

The application provides seven menu options:

```text
================================NETWORK DEVICE INVENTORY================================
1. Add a new device
2. View all devices
3. Search for a device
4. Update device status
5. Remove a device
6. View inventory summary
7. Exit
```

## Example Device Record

Each device is stored as a dictionary within the inventory list.

```python
new_device = {
    "hostname": "WEB-SERVER-01",
    "ip_address": "192.168.1.10",
    "device_type": "SERVER",
    "status": "Online"
}
```

## Current Limitations

- Inventory records are stored in memory and are lost when the application closes.
- Only IPv4 addresses are supported.
- Duplicate hostnames are prevented, but duplicate IP addresses are permitted.
- The application currently operates through a command-line interface.

## Future Improvements

Potential improvements for future versions include:

- Persistent storage using JSON or file handling.
- Introducing functions to improve code organisation.
- More advanced hostname validation.
- Filtering devices by type or operational status.
- Expanding the application to support IPv6 addresses.

## Learning Objectives

The main objective of this project was to apply Python fundamentals to a practical IT administration scenario.

It provided hands-on experience with data structures, loops, conditional logic, input validation and exception handling while developing a functional command-line application.

---

**Author:** Dominik Medecki

**Project:** Python Learning Portfolio
