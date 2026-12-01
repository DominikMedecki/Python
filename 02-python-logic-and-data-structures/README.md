# Python Logic and Data Structures – Tasks 5–10

[Back to portfolio](../README.md)

## Practical projects

- [Network Device Inventory](projects/01-network-device-inventory/README.md) — asset record management and IPv4 validation.
- [Network Log Analyser](projects/02-network-log-analyser/README.md) — authentication log analysis and reporting.

## Overview

This section documents my journey learning Python, starting with the fundamentals and gradually introducing more advanced programming concepts.

Each task focuses on a specific Python technique, supported by practical coding exercises designed to develop my understanding through hands-on experience.

The aim is to build a strong foundation in Python before progressing towards more advanced programming and cybersecurity-related projects.

## Topics Covered

### Python 5 – Nested If Statements

Nested `if` statements allow conditions to be placed inside other conditional statements.

They are useful when a decision depends on multiple conditions being met.

**Techniques covered:**
- Nested `if`, `else` and `elif` statements.
- Boolean variables.
- Multiple levels of conditional checks.
- Understanding indentation and code blocks.

**Example:**

```python
age = 16
is_graduated = True
is_licensed = False

if age >= 16:
    if is_graduated:
        if is_licensed:
            print("All requirements met")
        else:
            print("Missing a driving licence")
    else:
        print("Not graduated")
else:
    print("Under the required age")
```

### Python 6 – Loops and If Statements

Loops allow code to execute repeatedly, either for a set number of times or while a condition remains true.

**Techniques covered:**
- `for` loops.
- `while` loops.
- `range()` function.
- Start, stop and step values.
- Using `if` statements inside loops.
- Using `break` to exit a loop.
- Using Boolean variables to control loops.

**Example:**

```python
for number in range(0, 11, 2):
    print(number)

run = True

while run:
    choice = input("Enter A to continue or B to exit: ").upper()

    if choice == "A":
        print("Hello")
    elif choice == "B":
        run = False
```

### Python 7 – Chained Conditions

Chained conditions allow multiple Boolean expressions to be combined when making decisions.

**Techniques covered:**
- `and` – All conditions must be true.
- `or` – At least one condition must be true.
- `not` – Reverses a Boolean condition.
- Combining multiple conditions.
- Using conditions to control loops.

**Example:**

```python
age = 16
in_school = True

while age == 16 or in_school:
    print("Might still be in school and 16")

    if in_school:
        choice = input("Are you still in school? ").lower()

        if choice == "n":
            in_school = False

    age = int(input("How old are you? "))
```

### Python 8 – Lists

Lists are used to store multiple values in a single variable. They are ordered, allow duplicate values and can be modified after creation.

**Techniques covered:**
- Creating lists.
- Accessing elements using indexes.
- Understanding that list indexing starts at `0`.
- Modifying existing elements.
- Adding elements using `.append()` and `.insert()`.
- Removing elements using `.remove()` and `.pop()`.
- Copying lists using `.copy()`.
- Sorting values using `sorted()`.
- Counting occurrences using `.count()`.
- Accessing elements using slicing.
- Understanding multidimensional lists.

**Example:**

```python
levels = [1, 8, 2, 5, 7, 4, 6]

print(levels[0])

levels.append(9)
levels.insert(1, 0)
levels.remove(8)

print(levels)
print(sorted(levels))
print(levels.count(5))
print(levels[::2])
```

Lists can contain different data types, although keeping related values of the same type often makes them easier to manage.

### Python 9 – Tuples

Tuples are used to store multiple values in a single variable, similar to lists. However, tuples are immutable, meaning their contents cannot be changed after creation.

They are useful when working with collections of information that should remain unchanged.

**Techniques covered:**
- Creating tuples.
- Accessing elements using indexes.
- Understanding zero-based indexing.
- Using tuple slicing.
- Checking the length of a tuple with `len()`.
- Counting values using `.count()`.
- Finding positions using `.index()`.
- Understanding the difference between mutable lists and immutable tuples.

**Example:**

```python
supported_ports = (22, 80, 443, 3389)

print(supported_ports[0])
print(supported_ports[1:3])
print(len(supported_ports))
print(supported_ports.count(80))
print(supported_ports.index(443))
```

Unlike lists, tuple elements cannot be added, removed or reassigned after creation.

### Python 10 – Dictionaries

Dictionaries store information using key-value pairs. Each key is used to access its corresponding value.

They are useful when information needs to be organised and retrieved using descriptive identifiers rather than numerical indexes.

**Techniques covered:**
- Creating dictionaries.
- Understanding key-value pairs.
- Accessing values using keys.
- Adding new key-value pairs.
- Updating existing values.
- Removing entries using `.pop()`.
- Retrieving keys and values.
- Using `.get()` to safely retrieve values.
- Understanding that dictionary keys must be unique.

**Example:**

```python
device = {
    "hostname": "web-server-01",
    "ip_address": "192.168.1.10",
    "status": "Online"
}

print(device["hostname"])

device["status"] = "Offline"
device["location"] = "Network Room"

print(device.get("ip_address"))

device.pop("location")

print(device)
```

Dictionaries are mutable, meaning their contents can be added, updated and removed after creation.

## Comparing Collection Types

| Feature | Lists | Tuples | Dictionaries |
|---|---|---|---|
| Ordered | Yes | Yes | Yes (insertion order) |
| Mutable | Yes | No | Yes |
| Allows duplicates | Yes | Yes | Values can repeat; keys cannot |
| Access method | Index | Index | Key |
| Syntax | `[]` | `()` | `{}` |

## What I Have Learned

Through these exercises, I have developed my understanding of Python's core programming techniques and how they can be combined to create more useful programmes.

Some of the key skills developed include:

- Controlling programme flow using conditional statements.
- Automating repeated tasks using loops.
- Combining Boolean expressions.
- Managing collections of information.
- Understanding the differences between lists, tuples and dictionaries.
- Improving code organisation through indentation and structured logic.

## Future Learning

The next stage of my Python learning journey will focus on:

- Functions and reusable code.
- More advanced data structures.
- File handling.
- Exception handling.
- Object-oriented programming.
- Practical programming projects related to cybersecurity.

---

**Learning approach:** Each topic is documented alongside practical exercises. The original code is kept as a record of my progress, with opportunities to revisit and improve earlier projects as I develop new skills.
