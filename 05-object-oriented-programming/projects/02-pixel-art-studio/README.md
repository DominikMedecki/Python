# Pixel Art Studio

[Python portfolio](../../../README.md) · [Object-Oriented Programming](../../README.md)

Pixel Art Studio is a desktop editor for drawing transparent sprites, testing repeating tiles and animating game characters. Draw on a 16 × 16, 32 × 32 or 64 × 64 canvas. At 1× export, each square becomes one PNG pixel.

## Run locally

Tested on Windows with Python 3.15.2 and pygame-ce 2.5.8. Python must include Tkinter. Run `python -m tkinter` to check that a test window opens.

From the root of the Python repository, run these commands in PowerShell.

```powershell
cd 05-object-oriented-programming/projects/02-pixel-art-studio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

With an existing environment, run `python -m pip install -r requirements.txt` followed by `python main.py`. The package is called `pygame-ce` and the Python import is `pygame`. Keep `main.py` and `studio.py` together.

## Make a two-frame sprite

1. Start with 16 × 16. Choose a colour on the wheel, set Alpha to 100% and draw a face with Brush. The checkerboard shows transparency.
2. Add a layer named Eyes. Paint two eyes, then click Duplicate to copy the frame.
3. On the second frame, clear the Eyes layer and draw two short horizontal lines. Enable Onion to see where the open eyes were.
4. Set the speed to 2 FPS and press Space. The face should blink. Pause and save a `.pixel` project to keep both frames and layers.
5. Choose 1× and click Sheet. The result is a 32 × 16 PNG with the open eyes on the left and closed eyes on the right. Use PNG for just the current frame.

## Editor controls

| Action | Controls |
| --- | --- |
| Paint, erase, fill, sample | B, E, G, I |
| Draw a line, rectangle or circle | L, R, C |
| Select and move | S, drag a box, then drag inside it |
| Copy, paste or clear | Ctrl+C, Ctrl+V, Delete |
| Mirror horizontally | M |
| Zoom and pan | Mouse wheel and right-drag. Fit resets the view |
| Undo and redo | Ctrl+Z and Ctrl+Y |
| Save and open projects | Ctrl+S and Ctrl+O |
| Play or pause | Space |

- **Colour** — Click the colour readout to enter HEX or RGB. Use + Colour to keep a favourite, right-click to remove it, and Save set or Load set for custom palettes.
- **Layers** — Each frame has its own pixels. Layer names, visibility and ordering apply to every frame. Clear affects the selection or the visible area of the active layer.
- **Tiles** — Brushes and flood fill wrap across edges. The repeating preview helps spot seams.
- **Size** — Shrinking the canvas shows the top-left area. Hidden pixels remain in the project and reappear when the canvas grows.
- **Files** — Import PNG opens a new tab. Images larger than 64 pixels on either axis are scaled to fit. Library previews and renames PNGs in selected folders.

## How the code works

`main.py` contains the `Studio` class. Tkinter handles windows, buttons, keyboard shortcuts and mouse events. Pygame surfaces handle pixel drawing, compositing and PNG output. Each open tab owns a separate `Project` from `studio.py`.

### From a mouse click to a pixel

`Studio.point()` subtracts the displayed canvas origin and divides by the current cell width. For example, with an origin of (40, 40), a click at (92, 75) and 24-pixel cells, the result is column 2, row 1.

```python
column = (92 - 40) // 24  # 2
row = (75 - 40) // 24     # 1
```

Each frame contains a list of layer dictionaries. A dictionary maps an (x, y) coordinate to a red, green, blue and alpha tuple. Missing coordinates are transparent. For example, this creates one opaque green pixel.

```python
from studio import Project

sprite = Project()
sprite.put((2, 1), (46, 204, 113, 255))
sprite.export("green_pixel.png")
```

### Drawing and history

- `press()` captures the starting state. During a drag, `line()` interpolates between mouse positions so a quick stroke leaves no gaps. `brush()` applies the width, mirror and tile settings.
- `fill()` visits matching horizontal and vertical neighbours using a stack and a set of visited coordinates. The set prevents repeated visits when tiles wrap.
- `release()` commits the whole gesture as one undo step. Each project keeps up to 50 history entries.
- `render()` composites visible layers in order. `export()` places frames side by side for a sheet and scales the output without smoothing. Grid lines, selections and onion skins stay out of the PNG.

### Saving and recovery

The editable `.pixel` file stores JSON containing the canvas size, layer metadata, frame pixels and playback speed. Each pixel is stored as `[x, y, red, green, blue, alpha]`. A PNG only contains the rendered artwork.

Every 15 seconds the editor saves unsaved project snapshots to `.studio-recovery.json` beside the application. After an interrupted session, reopen the editor to restore them. Save recovered tabs to keep them permanently. The settings file stores palettes and local library paths. Both files are ignored by Git and require a writable project directory.

## Run the tests

From this project folder, use a desktop session with Tkinter available. The tests create a hidden window and use temporary files.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

`test_studio.py` exercises drawing, selections, undo and redo, layers, palette storage, animation ordering, project recovery, PNG transparency and export dimensions at all three canvas sizes.
