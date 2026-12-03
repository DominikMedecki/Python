# Dungeon Crawler – Version 1.0

A text-based fantasy adventure developed to practise object-oriented programming in Python.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md)

## Overview

Explore five rooms with a 70% chance of encountering an enemy in each room. Choose actions during turn-based encounters and manage limited healing potions. The game ends when all rooms have been explored or the player's health reaches zero.

## Features

- Player and enemy classes with independent instance attributes.
- Four randomly selected fantasy enemy types.
- Turn-based combat and three healing potions.
- Input validation and health limits.
- Five-room progression and final game statistics.

## Game flow

```mermaid
flowchart TD
    A["Create player"] --> B["Explore room"]
    B --> C{"Encounter?"}
    C -->|Yes| D["Combat"]
    C -->|No| E["Continue"]
    D --> F{"Player alive?"}
    F -->|Yes| E
    F -->|No| G["Defeat summary"]
    E --> H{"Five rooms explored?"}
    H -->|No| B
    H -->|Yes| I["Victory summary"]
```

## Python techniques

| Technique | Application |
|---|---|
| Classes and objects | Model the player and enemies |
| `__init__()` | Initialise attributes on each object |
| `self` | Access the current instance |
| Instance methods | Modify health, use potions and check survival |
| Object parameters | Pass player and enemy objects to combat |
| `random.choice()` | Choose enemy attributes from a list of tuples |
| `random.random()` | Generate encounter probability |
| `min()` and `max()` | Enforce upper and lower health limits |
| Conditional expression | Convert survival into a victory or defeat result |

## Getting started

Python 3 is required. No external dependencies.

```bash
git clone https://github.com/DominikMedecki/Python.git
cd Python/05-object-oriented-programming/projects/01-dungeon-crawler
python dungeon_v1.py
```

Enter your character's name and choose 1 to attack or 2 to use a potion during encounters.

## Example summary

```text
========== DUNGEON SUMMARY ==========
Player Name: Dominik
Health: 45/100
Potions remaining: 1
Enemies defeated: 3
Result: Victory
=====================================
```

## Testing and development

| ID | Scenario | Initial result | Final result |
|---|---|---|---|
| T01 | Create player | Pass | Pass |
| T02 | Attack enemy | Pass | Pass |
| T03 | Receive damage | Pass | Pass |
| T04 | Use potion | Fail — 52 HP and 3 potions | Pass — 82 HP and 2 potions |
| T05 | Heal at full health | Pass | Pass |
| T06 | Heal without potions | Pass | Pass |
| T07 | Invalid action | Pass | Pass |
| T08 | Defeat enemy | Pass | Pass |
| T09 | Player reaches zero health | Pass | Pass |
| T10 | Survive five rooms | Fail — premature victory messages | Pass — victory once after room 5 |
| T11 | Empty room | Pass; display issue identified | Pass |
| T12 | Final summary | Fail — summary missing | Pass after targeted retest and spelling correction |

### Defect resolution

- **T04:** The healing call was unreachable after a `continue`. Moving it into the valid potion branch restored healing.
- **T10:** The victory message was inside the room loop. Moving it outside ensured a single final result.
- **T11:** The empty-room message was attached to the survival check. Correcting indentation placed it in the encounter's alternative branch.
- **T12:** The summary was missing from the main workflow. Calling it after exploration and correcting the potion label resolved the issue.

Initial developer-reported tests: **9/12 passed**. Final developer-reported results: **12/12 passed**. The reconstructed release also passed 12 scripted checks using controlled inputs and encounter outcomes.

## Future improvements

- Inventory and equipment.
- Character progression and additional room types.
- Game balancing and persistent save data.

---

**Author:** Dominik Medecki  
**Status:** Version 1.0 complete  
[Source code](dungeon_v1.py)
