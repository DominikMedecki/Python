# Personal Finance Calculator

## Overview

A beginner Python project that calculates monthly income, expenses, and remaining balance. The program also provides basic financial feedback, budget warnings and savings goal tracking.

This project was developed as part of my Python learning journey, applying fundamental programming concepts to a practical real-world scenario.

## Features

- **Income Tracking:** Collects the user's monthly income.
- **Expense Calculation:** Calculates total expenses using rent, food and other monthly costs.
- **Remaining Balance:** Determines how much money remains after expenses.
- **Percentage Calculation:** Calculates the percentage of income remaining.
- **Budget Warnings:** Provides feedback based on the remaining balance.
- **Savings Goal:** Checks whether the user has enough money remaining to reach their monthly savings target.
- **Input Validation:** Prevents zero or negative savings goals and avoids division by zero when calculating percentages.

## Python Concepts Used

| Concept | Application |
|---|---|
| `print()` | Displays information and financial summaries |
| `input()` | Collects user information |
| Variables | Stores income, expenses and calculations |
| Data Types | Uses strings and floating-point numbers |
| Arithmetic Operators | Calculates expenses, balances and percentages |
| Comparison Operators | Compares balances against budget and savings targets |
| `if / elif / else` | Controls program decisions |
| Nested Conditions | Checks budget ranges and savings goals |
| F-Strings | Formats financial values to two decimal places |

## How It Works

1. The user enters their name and monthly income.
2. The program collects rent, food, and other expenses.
3. Total expenses and remaining balance are calculated.
4. The remaining income percentage is calculated if income is greater than zero.
5. The program displays a financial summary.
6. Budget feedback is provided based on the remaining balance.
7. The user enters a savings goal.
8. The program checks whether the savings goal has been achieved and calculates the amount still needed if necessary.

## Example Output

```text
Welcome to the Personal Finance Calculator!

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

## What I Learned

Through this project, I better understood Python fundamentals and how different programming concepts work together.

In particular, I practised:
- Working with user input and converting data types.
- Performing calculations using variables.
- Using conditional statements to control program behaviour.
- Implementing basic input validation.
- Formatting numerical output using f-strings.
- Breaking down a practical problem into smaller programming tasks.

## Future Improvements

As I progress through Python, I plan to revisit this project and introduce more advanced concepts.

Potential improvements include:
- Using loops to allow repeated calculations.
- Using functions to organise the program.
- Using lists or dictionaries to manage different expenses.
- Adding more detailed financial reports.
- Introducing data storage to save monthly financial records.

---

**Project:** Python Fundamentals  
**Status:** Completed – Version 1.0
