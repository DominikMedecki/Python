# Python Fundamentals – Tasks 1–4

[Back to portfolio](../README.md)

## Practical projects

- [Personal Finance Calculator](projects/01-personal-finance-calculator/README.md) — arithmetic, input and business logic.
- [Password Security Auditor](projects/02-password-security-auditor/README.md) — string processing and security-related validation.

## Task 1 – Introduction to Python and the Print Function

### Setting up Python
- Downloaded and installed the latest version of Python from [python.org](https://www.python.org/).
- Downloaded Visual Studio Code (VS Code) to use as my dedicated code editor (IDE).
- Installed the Python extension in VS Code.
- Created a dedicated folder to organise Python projects and exercises.
- Set up the Python environment and interpreter in VS Code.
- Created and executed my first Python script.

### The `print()` Function
- `print()` is used to display information in the terminal.
- It can display:
  - Text (strings).
  - Numbers (integers and floats).
  - Variables.
  - Results of calculations.
- Text must be placed inside quotation marks (`""` or `''`).
- Multiple values can be displayed using commas.
- Each `print()` statement normally starts on a new line.

**Examples:**

```python
print("Hello World")

print(10)

print("My age is:", 25)

name = "John"
print("Hello", name)
```

### Additional Information
- `\n` creates a new line within a string.
- `\t` adds a tab space.
- `sep` changes the separator between multiple values.
- `end` changes what is printed at the end of a statement.

**Examples:**

```python
print("Hello\nWorld")

print("Python", "Programming", sep="-")

print("Hello", end=" ")
print("World")
```

**Explanation:**

The `print()` function is one of the most basic but important functions in Python. It allows information to be displayed to the user and is particularly useful when testing code, displaying results and debugging programs.

---

## Task 2 – Variables, Data Types and User Input

### Variables
- Variables are used to store information that can be accessed and changed throughout a program.
- A variable is created by assigning a value using the `=` operator.
- Variable names are case-sensitive.
  - `Name` and `name` are treated as two different variables.
- Variable names cannot start with a number.
- Variable names should not contain spaces.
- Use descriptive names to make code easier to understand.
- Python does not require you to declare a variable's data type beforehand.

**Examples:**

```python
name = "Penny"
age = 25
height = 1.85
confirm = True
```

### Common Data Types

- **String (`str`)**
  - Used to store text.
  - Must be surrounded by quotation marks.

```python
name = "Penny"
```

- **Integer (`int`)**
  - Used to store whole numbers without decimal places.

```python
age = 25
```

- **Float (`float`)**
  - Used to store numbers containing decimal places.

```python
height = 1.85
```

- **Boolean (`bool`)**
  - Stores either `True` or `False`.
  - Useful when working with conditions and logical operations.

```python
confirm = True
```

### User Input – `input()`
- `input()` allows users to enter information while a program is running.
- The information entered is returned as a string by default.
- If you want to perform calculations with numerical input, you must convert it into the appropriate data type.
- You can store user input inside a variable.

**Examples:**

```python
name = input("Enter your name: ")

age = int(input("Enter your age: "))

height = float(input("Enter your height: "))
```

### Type Conversion (Casting)

- `int()` converts a value into an integer where possible.
- `float()` converts a value into a floating-point number.
- `str()` converts a value into a string.
- `bool()` converts a value into a Boolean.
- `type()` identifies the data type of a variable.

**Examples:**

```python
number = "10"

number = int(number)

print(number)
print(type(number))
```

**Explanation:**

Variables allow information to be stored and reused throughout a program. Understanding data types is important because Python treats text and numbers differently. Remember that `input()` always returns a string, so numerical input needs to be converted before performing mathematical calculations.

---

## Task 3 – Operators and Different Data Types

### What Are Operators?
- Operators are symbols used to perform operations on variables and values.
- Python has several different types of operators.
- Operators can be used for mathematical calculations, comparisons and logical decisions.

### Arithmetic Operators

Used to perform mathematical calculations.

| Operator | Name | Example | Result |
|---|---|---|---|
| `+` | Addition | `5 + 3` | 8 |
| `-` | Subtraction | `5 - 3` | 2 |
| `*` | Multiplication | `5 * 3` | 15 |
| `/` | Division | `10 / 2` | 5.0 |
| `%` | Modulus | `10 % 3` | 1 |
| `**` | Exponentiation | `2 ** 3` | 8 |
| `//` | Floor Division | `10 // 3` | 3 |

### Comparison Operators

Used to compare two values. These operators return either `True` or `False`.

| Operator | Meaning | Example |
|---|---|---|
| `==` | Equal to | `5 == 5` |
| `!=` | Not equal to | `5 != 3` |
| `>` | Greater than | `10 > 5` |
| `<` | Less than | `5 < 10` |
| `>=` | Greater than or equal to | `5 >= 5` |
| `<=` | Less than or equal to | `5 <= 10` |

### Assignment Operators

Used to assign or update values stored in variables.

| Operator | Example | Equivalent |
|---|---|---|
| `=` | `x = 5` | Assign 5 to x |
| `+=` | `x += 2` | `x = x + 2` |
| `-=` | `x -= 2` | `x = x - 2` |
| `*=` | `x *= 2` | `x = x * 2` |
| `/=` | `x /= 2` | `x = x / 2` |

### Logical Operators

Used to combine multiple conditions.

- `and`
  - Returns `True` when both conditions are true.
- `or`
  - Returns `True` when at least one condition is true.
- `not`
  - Reverses the Boolean result.

**Examples:**

```python
print(5 > 2 and 10 > 5)
print(5 > 10 or 10 > 5)
print(not True)
```

### Case Sensitivity
- Python is case-sensitive.
- Uppercase and lowercase letters are treated differently.
- This applies to variable names, function names and Boolean values.
- For example, `True` is valid, but `true` is not.
- Strings are also case-sensitive when comparing their contents.

**Examples:**

```python
print("hello" == "Hello")  # False

name = "Penny"
Name = "John"

print(name)
print(Name)
```

### Checking Data Types

- The `type()` function identifies the type of a variable or value.
- This is useful when checking user input and troubleshooting unexpected results.

```python
num1 = 10
num2 = 3.14
name = "Python"

print(type(num1))
print(type(num2))
print(type(name))
```

**Explanation:**

Operators allow Python to perform calculations, compare values and make logical decisions. Understanding the difference between arithmetic, comparison, assignment and logical operators is essential when progressing towards conditional statements, loops and more complex programs.

---

## Task 4 – Conditional Statements: If, Elif, Else and OR

### What Are Conditional Statements?
- Conditional statements allow a program to make decisions based on specific conditions.
- They check whether a condition is `True` or `False`.
- Depending on the result, Python executes the relevant block of code.
- Conditional statements are commonly used when validating user input or controlling how a program behaves.

### If Statements
- `if` is used to check the first condition.
- If the condition is `True`, the indented code underneath it will execute.
- If the condition is `False`, Python moves on to the next condition or statement.

**Example:**

```python
age = 25

if age >= 18:
    print("You are an adult")
```

### Elif Statements
- `elif` stands for "else if".
- It allows additional conditions to be checked if the previous condition was `False`.
- You can use multiple `elif` statements within the same conditional structure.
- Python checks them in order and executes the first condition that evaluates to `True`.

**Example:**

```python
age = 16

if age >= 18:
    print("You are an adult")
elif age >= 16:
    print("You are 16 or older")
```

### Else Statements
- `else` executes when none of the previous conditions have been met.
- Only one `else` statement can be used at the end of a single if/elif/else structure.
- It does not require a condition.

**Example:**

```python
age = 15

if age >= 18:
    print("You are an adult")
elif age >= 16:
    print("You are nearly an adult")
else:
    print("You are under 16")
```

### OR Operator
- `or` is a logical operator used to check multiple conditions.
- The condition returns `True` if at least one of the conditions is true.
- It can be used alongside `if` and `elif` statements.
- Both conditions do not need to be true.

**Example:**

```python
age = 20

if age < 18 or age > 65:
    print("Special category")
else:
    print("Standard category")
```

### Using AND and NOT
- `and` requires both conditions to be true.
- `not` reverses the result of a condition.
- These can also be used inside conditional statements.

**Example:**

```python
age = 25
confirm = True

if age >= 18 and confirm:
    print("Access granted")
```

### Indentation and Brackets
- Python uses indentation to determine which statements belong to a conditional block.
- Use consistent indentation, normally four spaces.
- Incorrect indentation can cause an `IndentationError` or change how the program behaves.
- Parentheses can be used around conditions to make them easier to read, but they are not always required.
- Always make sure opening and closing parentheses match.

**Example:**

```python
age = 20

if (age >= 18):
    print("Access granted")
```

### Important Considerations
- Conditions are checked from top to bottom.
- The order of conditions matters.
- Python executes the first matching condition and skips the remaining `elif` and `else` branches.
- When comparing numerical user input, convert the input from a string into an integer or float first.
- Be careful when placing conditions that overlap, as an earlier condition might prevent a later one from being reached.

**Explanation:**

Conditional statements let programs make decisions and respond differently based on the information provided. `if`, `elif`, and `else` form the foundation of decision-making in Python, while logical operators such as `or` and `and` let you check multiple conditions at once.
