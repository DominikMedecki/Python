# Fieldbook

A single-user local notebook built with Flask, SQLite, Jinja and a small JavaScript preview. Keep the server on localhost. There is no authentication.

## Windows PowerShell

From the project directory, set up once with Python 3.11 or newer (tested on 3.14).

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch and open http://127.0.0.1:5000/ in a browser. Stop with Ctrl+C.

```powershell
.\.venv\Scripts\python.exe main.py
```

## macOS and Linux

From the project directory, run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Open http://127.0.0.1:5000/ in a browser.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

All eight automated tests passed before publication. Flask's test client uses a temporary SQLite file per test. Restart tests build another app using the same file. Upgrade tests build earlier schemas.

For a browser check, type Markdown and watch the preview, save and reopen the note, then download the source. Try Delete and Cancel before confirming deletion on a throwaway note. Tab through controls and resize below 700px to check focus and stacked panels.

## How it works

- Version 1 added editing, title validation, UTC timestamps, and a separate confirmation page for deletion.
- Version 2 added case-insensitive substring search, pins and comma-separated tags. Edit the tag field to remove tags. Pinning leaves edit times unchanged.
- Version 3 added Markdown, live local preview and UTF-8 export. New notes use Markdown. Existing plain text stays literal until you select conversion and save. Both preview and saved display use markdown-it-py with HTML and images disabled. Links allow HTTP, HTTPS and mailto.

The app checks SQLite columns at startup and adds missing ones with defaults. It stores original bodies in notes.sqlite3 beside main.py. The database and its sidecar files are ignored by Git. Back up the database with Flask stopped before moving or upgrading the project.
