import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import monitor as m


class Tests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "data"
        self.root.mkdir()
        self.a = self.root / "a"
        self.a.write_text("abc")
        self.b = self.root / "b"
        self.b.write_text("bye")
        self.monitor = m.Monitor(self.base / "state")
        self.monitor.add("demo", self.root)
        self.file = self.monitor.state / "demo/baseline.json"
        self.monitor.baseline("demo")

    def test_clean(self):
        self.assertEqual(self.monitor.scan("demo")["findings"], [])

    def test_changes(self):
        original = self.file.read_bytes()
        self.a.write_text("xyz")
        self.b.unlink()
        (self.root / "c").touch()
        changes = self.monitor.scan("demo")["findings"]
        self.assertEqual([x["kind"] for x in changes], ["MODIFIED", "DELETED", "ADDED"])
        self.assertEqual(original, self.file.read_bytes())

    def test_multiple_and_rules(self):
        other = self.base / "other"
        other.mkdir()
        self.monitor.add("second", other, ["*.tmp", "cache"])
        self.monitor.baseline("second")
        (other / "cache").mkdir()
        (other / "cache/x").touch()
        (other / "a.tmp").touch()
        (other / "keep").touch()
        reports = [self.monitor.scan(n) for n in self.monitor.folders()]
        self.assertEqual([r["counts"]["ADDED"] for r in reports], [0, 1])
        self.monitor.add("second", other, ["keep"])
        with self.assertRaisesRegex(ValueError, "exclusions"):
            self.monitor.scan("second")

    def test_denied(self):
        from unittest.mock import patch
        sub = self.root / "private"
        sub.mkdir()
        (sub / "secret").touch()
        self.monitor.baseline("demo", True)
        original = Path.iterdir

        def restricted(path):
            if path == sub:
                raise PermissionError("denied")
            return original(path)

        with patch.object(Path, "iterdir", restricted), patch.object(m, "digest", side_effect=PermissionError()):
            report = self.monitor.scan("demo")
        self.assertEqual(report["findings"], [])
        self.assertEqual([e["kind"] for e in report["errors"]], ["FILE", "FILE", "DIRECTORY"])
        self.assertEqual(self.monitor.history("demo"), [report])

    def test_invalid_state(self):
        self.monitor.scan("demo")
        history = next((self.file.parent / "history").iterdir())
        for file, action in [(history, self.monitor.history), (self.file, self.monitor.scan),
                             (self.monitor.config, self.monitor.scan)]:
            file.write_text("{}")
            with self.assertRaisesRegex(ValueError, "Invalid"):
                action("demo")


    def test_watch(self):
        from watch import watch
        from unittest.mock import Mock, patch
        self.a.write_text("xyz")
        notify = Mock()
        wait = Mock(side_effect=[False, True])
        with patch("builtins.print") as output:
            watch(self.monitor, 3, wait, notify)
        self.assertEqual(wait.call_count, 2)
        wait.assert_called_with(3)
        notify.assert_called_once()
        output.assert_called_once()
        reports = self.monitor.history("demo")
        self.assertEqual([r["counts"]["MODIFIED"] for r in reports], [1, 1])
        for bad in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                watch(self.monitor, bad)

    def test_realert(self):
        from watch import watch
        from unittest.mock import Mock, patch
        self.a.write_text("xyz")
        edits = iter(["123", "abc", "123", None])

        def wait(seconds):
            value = next(edits)
            if value is None:
                return True
            self.a.write_text(value)

        notify = Mock()
        with patch("builtins.print"):
            watch(self.monitor, 1, wait, notify)
        self.assertEqual(notify.call_count, 3)
        self.assertEqual(self.monitor.active("demo")["files"]["a"],
                         m.hashlib.sha256(b"abc").hexdigest())

    def test_workflow(self):
        old = self.monitor.active("demo")
        self.a.write_text("xyz")
        first = self.monitor.scan("demo")
        proposal = self.monitor.review("demo")
        self.assertEqual(proposal["changes"], first["findings"])
        new = self.monitor.approve("demo", proposal)
        self.assertNotEqual(old["revision"], new["revision"])
        self.assertEqual(self.monitor.scan("demo")["findings"], [])
        latest, earlier = self.monitor.history("demo")
        self.assertEqual(earlier["counts"]["MODIFIED"], 1)
        self.assertEqual(earlier["revision"], old["revision"])
        self.assertEqual(latest["revision"], new["revision"])
        archive = self.file.parent / "revisions" / (old["revision"] + ".json")
        self.assertEqual(m.json.loads(archive.read_text()), old)

    def test_stale(self):
        proposal = self.monitor.review("demo")
        self.a.write_text("xyz")
        with self.assertRaisesRegex(ValueError, "Review"):
            self.monitor.approve("demo", proposal)
        with self.assertRaisesRegex(ValueError, "replace"):
            self.monitor.baseline("demo")
        self.assertEqual(self.monitor.active("demo")["revision"], proposal["previous"])

    def test_cli(self):
        import subprocess
        import sys

        def cli(*args):
            command = [sys.executable, "-B", str(Path(__file__).with_name("main.py")),
                       "--state", str(self.monitor.state), *args]
            return subprocess.check_output(command, text=True)

        other = self.base / "other"
        other.mkdir()
        cli("add", "other", str(other))
        cli("baseline", "other")
        self.assertEqual(cli("scan", "--all").count("No changes detected"), 2)
        self.a.write_text("xyz")
        self.b.unlink()
        (self.root / "c").touch()
        output = cli("scan", "demo")
        for line in ["MODIFIED a", "DELETED b", "ADDED c"]:
            self.assertIn(line, output)
        self.assertIn("MODIFIED a", cli("history", "demo"))

    def test_storage_and_missing_files(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            m.Monitor(self.root / "state").add("bad", self.root)
        self.file.unlink()
        with self.assertRaisesRegex(ValueError, "baseline.json"):
            self.monitor.scan("demo")
        self.monitor.config.unlink()
        with self.assertRaisesRegex(ValueError, "config.json"):
            self.monitor.folders()
