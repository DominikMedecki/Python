# IT Helpdesk Ticket System

A Python command-line application that simulates managing IT support requests.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md)

## Overview

**Application area:** IT support and service desk administration.

The project was developed across two versions to practise functions, input validation, CRUD operations and persistent JSON storage.

| Version | Features |
|---|---|
| [1.0](helpdesk_v1.py) | In-memory ticket management, permanent IDs within a session, deletion confirmation |
| [2.0](helpdesk_v2.py) | Automatic JSON loading and saving, persistent ticket IDs |

## Features

- Create tickets with a title, description, category, priority and status.
- View all tickets and update their status.
- Delete tickets by their unique ID with confirmation.
- Validate empty fields, menu selections, IDs and statuses.
- Preserve tickets and the next available ID between sessions in version 2.0.

## Program architecture

```mermaid
flowchart TD
    A["Start"] --> B["Load saved tickets (v2)"]
    B --> C["Main menu"]
    C --> D{"Selection"}
    D -->|View| E["Display tickets"]
    D -->|"Create, update, delete"| F["Validate and modify"]
    F --> G["Save changes (v2)"]
    G --> C
    E --> C
    D -->|Exit| H["End"]
```

## Technical skills demonstrated

| Technique | Application |
|---|---|
| Functions and parameters | Reusable ticket lookup with `find_ticket(action)` |
| Lists and dictionaries | Store and manipulate ticket records |
| Tuples and enumerate | Generate category and priority menus |
| Exception handling | Handle invalid numeric input and missing save files |
| Unique identifiers | Increment a counter when creating tickets |
| JSON serialisation | Save and restore state with `json.dump()` and `json.load()` |
| CRUD | Create, read, update and delete tickets |
| Manual functional testing | Identify defects, implement fixes and verify persistence |

## Getting started

Requires Python 3 and uses only the standard library.

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/04-python-file-handling-and-networking/projects/03-it-helpdesk-ticket-system
python helpdesk_v2.py
```

Run `python helpdesk_v1.py` to explore the first version. Version 2 creates `tickets.json` in the working directory after the first successful change.

## Testing and development

### Version 1.0 — initial functional tests

The initial manual test cycle produced six passes and one failure.

| Test | Observed result | Result |
|---|---|---|
| Create three tickets | IDs 1, 2 and 3 | Pass |
| Delete ticket 2 and create another | IDs 1, 3 and 4 | Pass |
| Empty title | Title and description cannot be empty. | Pass |
| Category 0 | Invalid category number. | Pass |
| Non-numeric ticket ID (`abc`) | Invalid ticket ID. Please enter a number. | Pass |
| Update nonexistent ticket 99 | Invalid ticket ID. | Pass |
| Cancel deletion | Ticket deleted immediately, subsequent `n` treated as an invalid menu option | Fail |

### Defect investigation and resolution

**Issue:** Deletion occurred immediately after a valid ticket ID was entered. The user had no opportunity to cancel.

**Fix:** Added a confirmation prompt before removing the ticket. Normalising the response with `.strip().lower()` accepts uppercase and lowercase responses. Only an explicit `y` confirms deletion.

```python
confirmation = input(f"Delete ticket {ticket['id']}? (y/N): ").strip().lower()
if confirmation != "y":
    print("Ticket deletion cancelled.")
    return
```

**Retest:** Entering `n` or pressing Enter displayed `Ticket deletion cancelled.` and ticket 1 remained available.

**Final result:** 7/7 manual tests passed after the fix.

### Version 2.0 — persistence testing

| Test | Observed result | Result |
|---|---|---|
| First launch | No tickets available. | Pass |
| Create ticket | JSON file contained ticket 1 after exit | Pass |
| Restart | Ticket 1 appeared in the list | Pass |
| Create another ticket | ID 2 assigned, next ID saved as 3 | Pass |
| Update and restart | Ticket 2 retained In Progress status | Pass |
| Delete and restart | Only ticket 2 appeared | Pass |
| Cancel deletion | Ticket 2 remained in JSON and after restart | Pass |

**Final result:** 7/7 manual persistence tests passed.

These results were recorded during development through console output and inspection of the JSON file.

## Limitations and future improvements

- Version 2 assumes existing JSON data has the expected structure.
- Add handling for malformed JSON and file-write errors.
- Add ticket filtering and search.
- Extend manual testing with automated unit tests.

---

**Author:** Dominik Medecki  
**Status:** Version 2.0 complete
