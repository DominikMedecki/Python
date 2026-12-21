import time
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from monitor import Monitor


class DesktopTest(unittest.TestCase):
    def test_dashboard(self):
        try:
            import tkinter as tk
            from dashboard import Dashboard
        except ImportError:
            self.skipTest("Tkinter unavailable")
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error).splitlines()[0])
        root.withdraw()
        self.addCleanup(root.destroy)
        with (
            TemporaryDirectory() as temp,
            patch("dashboard.messagebox.askyesno", return_value=True),
            patch("dashboard.messagebox.showerror") as errors,
        ):
            folder = Path(temp) / "data"
            folder.mkdir()
            file = folder / "sample"
            file.write_text("before")
            monitor = Monitor(Path(temp) / "state")
            monitor.add("demo", folder)
            monitor.baseline("demo")
            file.write_text("after")
            ui = Dashboard(root, monitor)
            self.addCleanup(ui.pool.shutdown)

            def click(index):
                ui.actions[index].invoke()
                deadline = time.monotonic() + 5
                while ui.selector.instate(["disabled"]):
                    root.update()
                    time.sleep(.01)
                    self.assertLess(time.monotonic(), deadline)
                errors.assert_not_called()

            click(0)
            self.assertIn("MODIFIED", ui.details.get("1.0", "end"))
            click(1)
            self.assertIn(ui.proposal["fingerprint"], ui.details.get("1.0", "end"))
            click(2)
            click(0)
            self.assertIn("No changes detected", ui.details.get("1.0", "end"))
            ui.history.current(1)
            ui.show()
            self.assertIn("MODIFIED", ui.details.get("1.0", "end"))
