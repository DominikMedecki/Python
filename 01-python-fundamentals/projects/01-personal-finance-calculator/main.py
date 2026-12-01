import math

print("Welcome to the Personal Finance Calculator!")

name = input("What is your name? ")
try:
    income = float(input("What is your monthly income? "))
    rent = float(input("What is your monthly rent? "))
    food = float(input("What is your monthly food expense? "))
    other_expenses = float(input("How much are your other monthly expenses? "))
except ValueError:
    print("Please enter valid numbers for income and expenses.")
    raise SystemExit(1)

if any(not math.isfinite(value) or value < 0 for value in (income, rent, food, other_expenses)):
    print("Income and expenses must be finite, non-negative numbers.")
    raise SystemExit(1)

total_expenses = rent + food + other_expenses
remaining_balance = income - total_expenses


if income > 0:
    remaining_percentage = (remaining_balance / income) * 100
    print("Financial Summary")
    print(f"Remaining Percentage: {remaining_percentage:.2f}%")
else:
    print("Cannot calculate percentage because income is zero.")

print("Name:", name)
print(f"Monthly Income: £{income:.2f}")
print(f"Total Expenses: £{total_expenses:.2f}")
print(f"Remaining Balance: £{remaining_balance:.2f}")

if remaining_balance > 0:
    print("You are saving money")
    if 200 <= remaining_balance <= 500:
        print("You need to monitor your spending")
    elif remaining_balance < 200:
        print("Warning: Your balance is below £200 ")
    else:
        print("Your balance is at a healthy amount")
elif remaining_balance == 0:
    print("You have broken even")
else:
    print("You are spending more than you earn")

try:
    savings_goal = float(input("What is your savings goal? "))
except ValueError:
    print("Please enter a valid number for the savings goal.")
    raise SystemExit(1)

if not math.isfinite(savings_goal) or savings_goal <= 0:
    print("Invalid savings goal. Please enter a positive value.")
else:
    if remaining_balance >= savings_goal:
        print("You've reached your goal this month")
    else: 
        amount_needed = savings_goal - remaining_balance 
        print("You haven't reached your goal this month ")
        print(f"You still need: £{amount_needed:.2f}")
