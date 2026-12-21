# Dungeon Crawler – Versions 1.0 and 2.0

A text-based fantasy adventure developed to practise object-oriented programming in Python.

[Back to learning section](../../README.md) · [Portfolio home](../../../README.md)

## Expanded graphical edition

The latest build adds seeded multi-room floors, skill trees, and local saves. [Play Expanded V2](expanded-v2/README.md).

## Version 1.0 – Text-based edition

### Overview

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

## Version 2.0 – Graphical edition

A playable single-room 2D dungeon using Pygame Community Edition. The player explores a textured arena, navigates walls, manages health and potions, and clears three fantasy enemies.

### Controls

| Key | Action |
|---|---|
| W / A / S / D | Move |
| Space | Attack a nearby enemy |
| I | Use a health potion |
| Window close button | Exit |

### Run version 2.0

From the project directory:

```bash
python -m pip install -r requirements.txt
python dungeon_v2.py
```

[Source code](dungeon_v2.py) · [Dependencies](requirements.txt)

### Features and technical concepts

| Feature | Python / Pygame technique |
|---|---|
| Game window and update loop | Display surface, event queue, 60 FPS clock |
| Player and enemy objects | Classes, instance attributes and methods |
| Pixel-art sprites and textured tiles | Image loading, scaling, blitting, clipping |
| Movement and walls | Independent axis collision checks |
| Enemy behaviour | Vector distance, detection radius and movement |
| Combat | Range checks, health limits and per-instance cooldowns |
| Health and potion HUD | Rectangle drawing and font rendering |
| Visual feedback | Timed golden attack ring |
| End screens | Playing, victory and game-over state |

The four included PNG assets were prepared from the AI-generated original dungeon art sheet.

### Game loop

```mermaid
flowchart TD
    A["Process input"] --> B["Update movement and combat"]
    B --> C{"Game state"}
    C -->|Playing| D["Render dungeon and HUD"]
    C -->|End| E["Render result screen"]
    D --> F["Update display"]
    E --> F
    F --> A
```

### Functional testing (v2.0)

Developer-reported headless tests and simulated input checks completed with **21/21 passes**.

| ID | Test | Observed behaviour | Result |
|---|---|---|---|
| T01 | Launch | 800 × 600 display and textures initialised | Pass (headless) |
| T02 | WASD | All four directions worked | Pass |
| T03 | Boundaries | Stopped at the right edge | Pass |
| T04 | Player wall collision | Wall blocked movement | Pass |
| T05 | Spawn | Three enemies spawned | Pass |
| T06 | Detection | Followed at 200 px, idle at 201 px | Pass |
| T07 | Enemy wall collision | Wall blocked movement | Pass |
| T08 | Player attack | Enemy lost 15 health | Pass |
| T09 | Attack range | Hit at 50 px, miss at 51 px | Pass |
| T10 | Player cooldown | Blocked at 499 ms, allowed at 500 ms | Pass |
| T11 | Enemy attack | Player lost 8 health | Pass |
| T12 | Enemy cooldown | Independent timers, blocked at 999 ms, allowed at 1,000 ms | Pass |
| T13 | Heal | Restored 30 HP and consumed one potion | Pass |
| T14 | Full health | Potion preserved | Pass |
| T15 | No potions | Health unchanged | Pass |
| T16 | Enemy removal | Enemy removed and HUD count reached zero | Pass |
| T17 | Attack effect | Visible at 149 ms, gone at 150 ms | Pass |
| T18 | Victory | VICTORY displayed after last enemy defeated | Pass |
| T19 | Defeat | GAME OVER displayed at zero health | Pass |
| T20 | End states | Movement, attacks and healing stopped | Pass |
| T21 | Quit | Simulated QUIT ended loop | Pass (headless) |

### Development and limitations

During development, correcting event-loop indentation, missing collision methods, attribute references and HUD rendering order resolved issues encountered when integrating graphical features. Movement uses direct pursuit and axis-aligned wall collisions. The original graphical release has one room and has no restart or save system.

## Future improvements

- Inventory and equipment.
- Character progression and additional room types.
- Game balancing and persistent save data.

---

**Author:** Dominik Medecki  
**Status:** Version 2.0 complete  
[Version 1.0](dungeon_v1.py) · [Version 2.0](dungeon_v2.py)
