def summary(situation, description, priority, action):
    print(f"Situation: {situation}")
    print(f"Description: {description}")
    print(f"Priority: {priority.upper()}")
    print(f"Action: {action}")
    print("===============================================")


while True:
    situation = input("What is the situation? ").strip()
    if situation:
        break
    print("Situation cannot be empty.")

while True:
    description = input("Describe the issue: ").strip()
    if description:
        break
    print("Description cannot be empty.")

while True:
    priority = input("Enter priority (high, medium, low): ").strip().lower()

    if priority == "high":
        action = "Fix problem ASAP"
    elif priority == "medium":
        action = "Schedule a fix soon."
    elif priority == "low":
        action = "The issue can wait."
    else:
        print("Invalid priority. Please enter High, Medium, or Low.")
        continue

    summary(situation, description, priority, action)
    break
