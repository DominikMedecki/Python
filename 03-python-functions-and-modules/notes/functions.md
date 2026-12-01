# Functions and Reusable Code

[Back to learning section](../README.md) · [Portfolio home](../../README.md)

## 1. Defining and calling functions

A function groups statements that perform a task. Defining it with `def` creates the function, and calling it executes its body.

```python
def welcome():
    print("Welcome to the inventory utility")

welcome()
```

## 2. Parameters and arguments

Parameters are names declared in a function definition. Arguments are the values passed in a call.

```python
def greet(name):
    print(f"Hello, {name}")

greet("Dominik")
```

Here, `name` is a parameter and `"Dominik"` is an argument.

## 3. Return values

The `return` statement ends a function and passes a value to the caller. A function without an explicit return value returns `None`.

```python
def add_numbers(a, b):
    return a + b

total = add_numbers(5, 10)
print(total)  # 15
```

## 4. Local and global scope

Parameters and variables assigned inside a function are normally local to that function. Names created at module level can be read by functions. Use parameters and return values where possible to make dependencies clear.

```python
def calculate_total(price, quantity):
    total = price * quantity
    return total

order_total = calculate_total(12, 3)
```

The local variable `total` is available inside `calculate_total()`.

## 5. Passing dictionaries

Functions can accept structured records as arguments.

```python
def display_device(device):
    print(f"Hostname: {device['hostname']}")
    print(f"Status: {device['status']}")

device = {"hostname": "LAB-PC", "status": "Online"}
display_device(device)
```

A dictionary is mutable. Use `copy()` when a separate record is required.

## 6. Calling functions from functions

Functions can work together to collect, organise and display data.

```python
def get_name(prompt):
    return input(prompt).strip()

def get_record():
    name = get_name("Enter a name: ")
    return {"name": name}

record = get_record()
print(record)
```

## 7. Exception handling and retry loops

A validation function can use a loop to keep requesting input until a valid value is provided.

```python
def get_positive_number(prompt):
    while True:
        try:
            number = int(input(prompt))
            if number <= 0:
                print("Enter a positive number.")
                continue
            return number
        except ValueError:
            print("Enter a whole number.")
```

`continue` restarts the loop. `return` exits the function once validation succeeds.

## 8. Program entry point

Organising application flow inside `main()` makes the script easier to read and its functions easier to import.

```python
def main():
    print("Application started")

if __name__ == "__main__":
    main()
```

Python sets `__name__` to `"__main__"` when the file is executed directly.

## 9. Modules and imports

A module is a Python file containing code that can be imported and reused. For example, importing `math` makes its mathematical functions available.

```python
import math

print(math.sqrt(25))
```

The next learning goal is splitting related functions into modules and importing them into a main application.

## 10. Development lessons

| Challenge | What I learned |
|---|---|
| Repeated input logic | Encapsulate shared behaviour in a function. |
| Variables used before assignment | Define values before referencing them. |
| String and integer comparisons | Keep compatible data types. |
| Logging executed after the menu loop | Place calls at the point where work must occur. |
| Invalid input ended the session | Use retry loops and exceptions. |
| Unreachable return | Check indentation and loop control. |

## Practical application

The [Firewall Simulation](../projects/01-firewall-simulation/README.md) demonstrates eleven functions, structured records, menu flow and reusable validation. Its development helped me practise debugging and function-based organisation.

[Project architecture diagrams](../../architecture-diagrams/README.md)
