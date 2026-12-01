# Personal Finance Calculator

A command-line budgeting tool that calculates monthly expenses, remaining income and progress towards a savings goal.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md) · [Architecture diagram](../../../architecture-diagrams/README.md#personal-finance-calculator)

## Overview

**Application area:** General Python scripting and business logic.

## Features

- Calculate total expenses, remaining balance and percentage of income remaining.
- Report overspending, break-even and budget warnings.
- Compare the remaining balance with a savings target.
- Reject non-numeric, negative or non-finite income and expense inputs.

## Technical skills demonstrated

| Skill | Application |
|---|---|
| Input and data types | Collect and convert user inputs to numbers. |
| Arithmetic and comparisons | Calculate balances and evaluate spending. |
| Conditional logic | Select budget feedback and savings results. |
| Exception handling | Handle invalid numeric input. |
| F-strings | Format currency and percentages. |

## Requirements

- Python 3.8 or later.
- Python standard library only.

## Getting started

From a terminal, clone the repository and run the project:

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/01-python-fundamentals/projects/01-personal-finance-calculator
python main.py
```

On systems where Python 3 is invoked as `python3`, use `python3 main.py`.

## Example usage

```text
What is your name? Alex
What is your monthly income? 2000
What is your monthly rent? 800
What is your monthly food expense? 250
How much are your other monthly expenses? 150
Financial Summary
Remaining Percentage: 40.00%
Name: Alex
Monthly Income: £2000.00
Total Expenses: £1200.00
Remaining Balance: £800.00
You are saving money
Your balance is at a healthy amount
What is your savings goal? 1000
You haven't reached your goal this month
You still need: £200.00
```

Try an income of £1,000 with expenses totalling £1,000 (break-even), expenses above income (overspending), and a savings goal below the remaining balance (goal achieved). Enter non-numeric or negative income to see validation.

## How it works

Collect income and expenses, calculate the remaining balance and compare it with fixed budget ranges. A percentage is calculated only when income is positive. The final step evaluates the savings goal.

## Limitations

The tool processes one monthly budget at a time. It keeps records in memory and uses floating-point arithmetic and simple fixed budget thresholds.

## What I learned

I practised translating requirements into calculations, handling invalid input and using conditional statements to produce understandable results.

## Future improvements

- Introduce functions and reusable validation.
- Support repeated calculations and flexible expense categories.
- Explore decimal arithmetic and storing monthly records.

---

**Author:** Dominik Medecki  
**Status:** Fundamentals project, version 1.0  
[Source code](main.py)
