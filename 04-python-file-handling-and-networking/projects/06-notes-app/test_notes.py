import sqlite3
import tempfile
import unittest
from pathlib import Path

from main import create_app


class Notes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.sqlite3"
        self.restart()

    def restart(self):
        app = create_app(self.path)
        app.testing = True
        self.client = app.test_client()

    def row(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        try:
            return db.execute("SELECT * FROM notes WHERE id=1").fetchone()
        finally:
            db.close()

    def save(self, title="First", body="Text", url="/new", **extra):
        return self.client.post(url, data=dict(title=title, body=body, **extra),
                                follow_redirects=True)

    def test_restart(self):
        self.assertIn(b"Note saved", self.save().data)
        self.restart()
        self.assertIn(b"Text", self.client.get("/notes/1").data)

    def test_edit_delete(self):
        self.save()
        old = self.row()
        self.save("Second")
        self.save("Updated", "Changed", "/notes/1/edit")
        new = self.row()
        self.assertEqual(new["created"], old["created"])
        self.assertGreater(new["edited"], old["edited"])
        self.assertEqual(new["body"], "Changed")
        page = self.client.get("/").data
        self.assertLess(page.index(b"Updated"), page.index(b"Second"))
        url = "/notes/1/delete"
        self.assertIn(b"Confirm deletion", self.client.get(url).data)
        self.client.post(url, data={"action": "cancel"})
        self.assertIsNotNone(self.row())
        self.client.post(url, data={"action": "confirm"})
        self.assertIsNone(self.row())

    def test_validation(self):
        response = self.save("   ", "Keep this")
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"Enter a title", response.data)
        self.assertIn(b"Keep this", response.data)
        self.assertIn(b"No notes yet", self.client.get("/").data)

    def test_search_tags_pin(self):
        self.save("Orchid", "Garden", tags=" Red, red , Blue ")
        self.save("Another", "orchid", tags="blue")
        self.assertEqual(self.row()["tags"], "Red, Blue")
        page = self.client.get("/?q=ORCHID").data
        self.assertLess(page.index(b"Another"), page.index(b"Orchid"))
        page = self.client.get("/?q=ORCHID&tag=red").data
        self.assertIn(b"Orchid", page)
        self.assertNotIn(b"Another", page)
        self.client.post("/notes/1/pin")
        page = self.client.get("/").data
        self.assertLess(page.index(b"Orchid"), page.index(b"Another"))
        self.client.post("/notes/1/pin")
        self.assertEqual(self.row()["pinned"], 0)
        self.save("Orchid", url="/notes/1/edit", tags="Blue")
        self.assertNotIn(b"Orchid", self.client.get("/?tag=Red").data)

    def test_upgrade_v1(self):
        self.path = self.path.with_name("old.sqlite3")
        db = sqlite3.connect(self.path)
        db.execute("""CREATE TABLE notes (id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL, body TEXT NOT NULL, created TEXT NOT NULL,
                   edited TEXT NOT NULL)""")
        db.execute("INSERT INTO notes VALUES(1,'Legacy','# literal','2025','2026')")
        db.commit()
        db.close()
        self.restart()
        self.assertEqual(self.row()["body"], "# literal")
        self.assertIn(b"# literal", self.client.get("/notes/1").data)

    def test_markdown_export(self):
        source = "\n# Café\n**bold** *em*\n\n- list\n\n[site](https://example.com)\n\n```\nx < y\n```\n"
        page = self.save("../../Trip notes", source).data
        self.assertEqual(self.row()["body"], source)
        edit = self.client.get("/notes/1/edit").get_data(as_text=True)
        from html import unescape
        self.assertIn(source, unescape(edit))
        preview = self.client.post("/preview", data={"body": source}).data
        self.assertIn(preview, page)
        for fragment in (b"<h1>", b"<strong>", b"<em>", b"<li>", b"<pre><code>",
                         b'href="https://example.com"'):
            self.assertIn(fragment, preview)
        with self.client.get("/notes/1/export") as download:
            self.assertEqual(download.data, source.encode())
            self.assertIn("filename=Trip_notes.md", download.headers["Content-Disposition"])

    def test_unsafe_markup(self):
        source = "<script>alert(1)</script>\n\n[x](JaVaScript:evil) [y](data:text/html,bad) [z](file:///a)"
        page = self.save(body=source).data
        preview = self.client.post("/preview", data={"body": source}).data
        self.assertIn(preview, page)
        self.assertIn(b"&lt;script&gt;", preview)
        self.assertNotIn(b"<script>", preview)
        self.assertNotIn(b"href=", preview)

    def test_upgrade_v2(self):
        self.path = self.path.with_name("v2.sqlite3")
        db = sqlite3.connect(self.path)
        db.execute("CREATE TABLE notes(id INTEGER PRIMARY KEY, title, body, created, edited, pinned, tags)")
        db.execute("INSERT INTO notes VALUES(1,'Old','*literal*','a','b',1,'Work')")
        db.commit()
        db.close()
        self.restart()
        self.assertEqual(self.row()["tags"], "Work")
        self.assertEqual(self.row()["pinned"], 1)
        self.assertIn(b"*literal*", self.client.get("/notes/1").data)
        page = self.save("Old", "*literal*", "/notes/1/edit", convert="on")
        self.assertIn(b"<em>literal</em>", page.data)
