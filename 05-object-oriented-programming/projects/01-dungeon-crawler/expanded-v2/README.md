# Dungeon Crawler | Expanded V2

A top-down fantasy dungeon crawler built with Python and Pygame Community Edition. Start in the grotto, explore a generated floor, find the golden key, and unlock the exit to descend to the next floor.

![Gameplay in a generated dungeon room](dungeon-gameplay.webp)

[Dungeon entrance](dungeon-entrance.webp) · [Skill tree](skill-tree.webp) · [Video options](video-options.webp)

## Run the game

From this folder, install the dependency and launch the game.

```bash
python -m pip install -r requirements.txt
python dungeon_v2.py
```

Choose **Play** from the main menu. Use **Options** to switch between windowed and full-screen display or adjust scaling.

## Controls

| Key | Action |
|---|---|
| W / A / S / D | Move |
| Space | Quick attack |
| E | Heavy attack |
| Shift | Guard |
| I | Use a healing potion |
| F | Interact with an entrance, exit, or chest |
| K | Open the skill tree |
| Q | Cast Frost Nova after unlocking it |
| Esc | Open or close the menu during play |

## Features

- Seeded multi-room floors with a minimap that reveals visited rooms.
- Quick and heavy attacks, guarding, healing potions, and enemy encounters.
- Combat, Magic, and Physical skill trees.
- Locked exits and optional chests.
- Local JSON save and load through the main menu. The game writes `save.json` beside the script.

## Code layout

| File | Role |
|---|---|
| `dungeon_v2.py` | Game loop, input, combat, menus, skill trees, and save/load |
| `dungeon_map.py` | Seeded room generation, walls, and room transitions |
| `room_art.py` | Room and landmark rendering |
| `assets/` | Sprites and artwork |

## Verification

The three Python files passed a syntax compilation check. A headless run with pygame-ce 2.5.8 rendered the main menu, dungeon entrance, a generated room, and the skill tree, then exited cleanly. For a desktop smoke test, start a run, enter the dungeon, cross into another room, and check that the minimap updates. Save from the menu, relaunch, and load the run to check persistence.

[Earlier versions](../README.md)
