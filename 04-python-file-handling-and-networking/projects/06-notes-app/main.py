import sqlite3
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from flask import (
    Flask, abort, current_app, g, redirect, render_template, request, send_file, url_for,
)
from markdown_it import MarkdownIt
from werkzeug.utils import secure_filename


markdown = MarkdownIt("commonmark", {"html": False, "breaks": True})
markdown.disable("image")  # Do not fetch remote content in a local notebook.
markdown.validateLink = lambda url: url.lower().startswith(("https://", "http://", "mailto:"))


def database():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.create_function("fold", 1, str.casefold)
    return g.db


def migrate(db):
    db.execute("""CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, body TEXT NOT NULL,
        created TEXT NOT NULL, edited TEXT NOT NULL
    )""")

    columns = {row["name"] for row in db.execute("PRAGMA table_info(notes)")}
    if "pinned" not in columns:
        db.execute("ALTER TABLE notes ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0")
    if "tags" not in columns:
        db.execute("ALTER TABLE notes ADD COLUMN tags TEXT NOT NULL DEFAULT ''")

    if "is_markdown" not in columns:
        db.execute("ALTER TABLE notes ADD COLUMN is_markdown INTEGER NOT NULL DEFAULT 0")


def split_tags(value):
    unique = {}
    for part in value.split(","):
        tag = part.strip()
        if tag:
            unique.setdefault(tag.casefold(), tag)
    return list(unique.values())


def create_app(path=Path(__file__).with_name("notes.sqlite3")):
    app = Flask(__name__)
    app.config["DATABASE"] = path
    @app.teardown_appcontext
    def close(error):
        if "db" in g:
            g.db.close()

    with app.app_context():
        with database() as db:
            migrate(db)

    def find(note_id):
        row = database().execute("SELECT * FROM notes WHERE id=?", (note_id,)).fetchone()
        if row is None:
            abort(404)
        return row

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()
        tag = request.args.get("tag", "").strip()
        db = database()
        tags = split_tags(",".join(row["tags"] for row in db.execute("SELECT tags FROM notes")))
        notes = db.execute("""
            SELECT * FROM notes
            WHERE instr(fold(title), ?) OR instr(fold(body), ?)
            ORDER BY pinned DESC, edited DESC, id DESC
        """, (query.casefold(), query.casefold())).fetchall()
        if tag:
            notes = [note for note in notes if tag.casefold() in
                     map(str.casefold, split_tags(note["tags"]))]
        return render_template("index.html", notes=notes, query=query,
                               tags=sorted(tags, key=str.casefold), selected=tag)

    @app.post("/notes/<int:note_id>/pin")
    def pin(note_id):
        find(note_id)
        with database() as db:
            db.execute("UPDATE notes SET pinned=1-pinned WHERE id=?", (note_id,))
        return redirect(url_for("index", q=request.args.get("q", ""),
                                tag=request.args.get("tag", "")))

    @app.get("/notes/<int:note_id>")
    def view(note_id):
        note = find(note_id)
        rendered = markdown.render(note["body"]) if note["is_markdown"] else None
        return render_template("view.html", note=note, rendered=rendered)

    @app.post("/preview")
    def preview():
        return markdown.render(request.form.get("body", ""))

    @app.get("/notes/<int:note_id>/export")
    def export(note_id):
        note = find(note_id)
        name = secure_filename(note["title"])[:100] or "note"
        return send_file(BytesIO(note["body"].encode("utf-8")), as_attachment=True,
                         download_name=name + ".md", mimetype="text/markdown")

    @app.route("/new", methods=["GET", "POST"])
    @app.route("/notes/<int:note_id>/edit", methods=["GET", "POST"])
    def edit(note_id=None):
        note = find(note_id) if note_id is not None else {}
        use_markdown = note_id is None or bool(note["is_markdown"])
        if request.method == "GET":
            return render_template("edit.html", note=note, use_markdown=use_markdown)
        use_markdown = use_markdown or "convert" in request.form
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "")
        tags = ", ".join(split_tags(request.form.get("tags", "")))
        if not title:
            return render_template("edit.html", note=request.form, use_markdown=use_markdown,
                                   error="Enter a title with some text."), 400
        now = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        with database() as db:
            if note_id is None:
                cursor = db.execute(
                    "INSERT INTO notes(title,body,created,edited,tags,is_markdown) "
                    "VALUES (?,?,?,?,?,?)",
                    (title, body, now, now, tags, use_markdown))
                note_id = cursor.lastrowid
            else:
                db.execute("UPDATE notes SET title=?, body=?, edited=?, tags=?, is_markdown=? "
                           "WHERE id=?",
                           (title, body, now, tags, use_markdown, note_id))
        return redirect(url_for("view", note_id=note_id, saved=1))

    @app.route("/notes/<int:note_id>/delete", methods=["GET", "POST"])
    def delete(note_id):
        note = find(note_id)
        if request.method == "GET":
            return render_template("delete.html", note=note)
        if request.form.get("action") != "confirm":
            return redirect(url_for("view", note_id=note_id))
        with database() as db:
            db.execute("DELETE FROM notes WHERE id=?", (note_id,))
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run()
