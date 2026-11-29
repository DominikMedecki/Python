# 🔐 Password Security Auditor

## Overview
A beginner Python project that evaluates password complexity using basic security rules. The programme checks password length, character types and assigns a security score out of 5.

This project was developed to practise Python fundamentals through a practical cybersecurity-related application.

## Features
- Checks for uppercase and lowercase letters.
- Detects numerical digits.
- Identifies special characters while ignoring whitespace.
- Evaluates password length.
- Checks whether complexity requirements are met.
- Calculates a security score out of 5.
- Provides recommendations for improving password complexity.
- Handles empty password input.

## Python Concepts Used
- **Variables:** Storing passwords, scores and assessment results.
- **User Input & Output:** Using `input()` and `print()`.
- **Data Types:** Working with strings, integers and Booleans.
- **String Methods:** Using `.isupper()`, `.islower()`, `.isdigit()`, `.isalnum()` and `.isspace()`.
- **Built-in Functions:** Using `len()` and `any()`.
- **Boolean Logic:** Combining conditions with `and` and `not`.
- **Conditional Statements:** Using `if`, `elif` and `else`.
- **Nested Conditions:** Organising multiple checks within conditional blocks.
- **Arithmetic Operators:** Using `+=` to calculate the security score.

## How It Works

1. The user enters a password.
2. The programme checks its length and character composition.
3. It evaluates whether the password meets the complexity requirements.
4. A score is calculated based on five criteria:
   - At least 12 characters.
   - Contains an uppercase letter.
   - Contains a lowercase letter.
   - Contains a number.
   - Contains a special character.
5. The programme displays an overall rating and recommendations for improvement.

## Security Scoring

| Score | Rating |
|---|---|
| 0–1 | Very Weak |
| 2–3 | Needs Improvement |
| 4 | Good |
| 5 | Excellent |

## Example Output

```text
Welcome to your password security auditor!
Enter a password: HelloWorld123!

Password meets complexity requirements
Strong password

Security score: 5/5 - Excellent
Password length: 14
```

## What I Learned

Through this project, I gained practical experience combining Python fundamentals to build a programme with multiple checks and conditions.

I particularly developed my understanding of Boolean logic, string methods, nested conditional statements and using `any()` to evaluate individual characters within a string.

## Future Improvements
- Introduce more advanced password strength analysis.
- Check passwords against commonly used password lists.
- Improve input validation and user interaction.
- Revisit the project when learning functions, lists and file handling.

---

**Note:** This project uses simplified educational rules to assess password complexity. It is not a professional password-strength assessment tool.
