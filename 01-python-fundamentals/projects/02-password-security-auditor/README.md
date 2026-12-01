# Password Security Auditor

A local command-line utility that evaluates a sample password against five educational complexity criteria.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#password-security-auditor)

## Overview

**Application area:** Cybersecurity fundamentals and password policy validation.

## Features

- Check minimum length, uppercase and lowercase letters, digits and special characters.
- Show a five-point complexity score and suggestions.
- Handle empty input and hide password entry in a supported terminal.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| String methods | Identify different character types. |
| Boolean logic and `any()` | Evaluate individual rules. |
| Conditional statements | Generate feedback and score descriptions. |
| `getpass` | Collect input without echoing characters in supported terminals. |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

From a terminal, clone the repository and run the project:

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/01-python-fundamentals/projects/02-password-security-auditor
python main.py
```

On systems where Python 3 is invoked as `python3`, use `python3 main.py`.

## Example usage

```text
Welcome to your password security auditor!
Enter a password:
Password meets complexity requirements
Strong password
Complexity score: 5/5 - Excellent
Password length: 14
```

Use the fictional example `HelloWorld123!` for the output shown above. Try an empty input or a short lowercase-only example to see feedback.

## How it works

Award one point for each of the five rules: at least 12 characters, an uppercase letter, a lowercase letter, a digit and a non-alphanumeric, non-whitespace character. Scores 0–1 are very weak, 2–3 need improvement, 4 is good and 5 is excellent.

## Limitations

Use fictional passwords for demonstrations. The score is a simplified educational complexity measure. It cannot measure password uniqueness, real-world guessing resistance or whether a password has been exposed.

## What I learned

I practised combining string methods, logical expressions and character checks to produce clear security-related feedback.

## Future improvements

- Separate rule evaluation and reporting into functions.
- Add automated checks for boundary cases and Unicode input.

---

**Author:** Dominik Medecki  
**Status:** Fundamentals project, version 1.0  
[Source code](main.py)
