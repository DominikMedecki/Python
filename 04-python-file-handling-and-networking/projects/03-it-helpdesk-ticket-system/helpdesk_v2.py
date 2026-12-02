import json

tickets = []
next_ticket_id = 1

def load_tickets():
    global tickets, next_ticket_id

    try:
        with open("tickets.json", "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return

    tickets = data["tickets"]
    next_ticket_id = data["next_ticket_id"]


def save_tickets():
    data = {"tickets": tickets, "next_ticket_id": next_ticket_id}
    with open("tickets.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


categories = ("Hardware", "Software", "Network", "Account", "Other")
priorities = ("Low", "Medium", "High", "Critical")
statuses = ("Open", "In Progress", "Resolved", "Closed")


def main():
    load_tickets()
    while True:
        print("====================================================")
        print("               IT HELPDESK TICKET SYSTEM")
        print("====================================================")
        print("1. Create a new ticket")
        print("2. View all tickets")
        print("3. Update a ticket")
        print("4. Delete a ticket")
        print("5. Exit")

        user_input = input("Please select an option (1-5): ").strip()
        if user_input == "1":
            create_ticket()
        elif user_input == "2":
            view_tickets()
        elif user_input == "3":
            update_ticket()
        elif user_input == "4":
            delete_ticket()
        elif user_input == "5":
            print("Exiting the program.")
            break
        else:
            print("Invalid option. Please try again.")


def create_ticket():
    global next_ticket_id

    try:
        title = input("Enter the ticket title: ").strip()
        description = input("Enter the ticket description: ").strip()
        if not title or not description:
            print("Title and description cannot be empty.")
            return

        print("Select a category:")
        for idx, category in enumerate(categories, start=1):
            print(f"{idx}. {category}")
        category_choice = int(input("Enter the category number: ").strip())
        if not 1 <= category_choice <= len(categories):
            print("Invalid category number.")
            return
        category = categories[category_choice - 1]

        print("Select a priority:")
        for idx, priority in enumerate(priorities, start=1):
            print(f"{idx}. {priority}")
        priority_choice = int(input("Enter the priority number: ").strip())
        if not 1 <= priority_choice <= len(priorities):
            print("Invalid priority number.")
            return
        priority = priorities[priority_choice - 1]
    except ValueError:
        print("Invalid input. Please enter a valid number.")
        return

    new_ticket = {
        "id": next_ticket_id,
        "title": title,
        "description": description,
        "category": category,
        "priority": priority,
        "status": "Open"
    }
    tickets.append(new_ticket)
    next_ticket_id += 1
    save_tickets()
    print("Ticket created successfully.")


def view_tickets():
    if not tickets:
        print("No tickets available.")
        return

    print("====================================================")
    print("               All Tickets")
    print("====================================================")
    for t in tickets:
        print(f"Ticket ID: {t['id']}")
        print(f"Title: {t['title']}")
        print(f"Description: {t['description']}")
        print(f"Category: {t['category']}")
        print(f"Priority: {t['priority']}")
        print(f"Status: {t['status']}")
        print("----------------------------------------------------")


def find_ticket(action):
    try:
        ticket_id = int(input(f"Enter the ticket ID to {action}: ").strip())
    except ValueError:
        print("Invalid ticket ID. Please enter a number.")
        return None

    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket

    print("Invalid ticket ID.")
    return None


def update_ticket():
    ticket = find_ticket("update")
    if ticket is None:
        return

    status_options = "/".join(statuses)
    new_status = input(f"Enter the new status ({status_options}): ").strip().title()
    if new_status not in statuses:
        print("Invalid status.")
        return

    ticket["status"] = new_status
    save_tickets()
    print("Ticket updated successfully.")


def delete_ticket():
    ticket = find_ticket("delete")
    if ticket is None:
        return

    confirmation = input(f"Delete ticket {ticket['id']}? (y/N): ").strip().lower()
    if confirmation != "y":
        print("Ticket deletion cancelled.")
        return

    tickets.remove(ticket)
    save_tickets()
    print("Ticket deleted successfully.")


if __name__ == "__main__":
    main()
