import math
import subprocess
import sys
import time
from pathlib import Path


def desktop(message):
    # A separate event loop lets the popup close without delaying the next scan.
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), message])


def popup(message):
    import tkinter as tk
    window = tk.Tk()
    window.title("File Integrity Monitor")
    window.attributes("-topmost", True)
    tk.Label(window, text=message, padx=24, pady=20).pack()
    window.after(5000, window.destroy)
    window.mainloop()


def watch(monitor, interval, wait=time.sleep, notify=desktop):
    if not math.isfinite(interval) or interval <= 0 or interval > 2147483:
        raise ValueError("Interval must be positive and at most 2147483 seconds")
    previous = {}
    while True:
        for name in sorted(monitor.folders()):
            try:
                report = monitor.scan(name)
            except (ValueError, OSError) as error:
                print("ERROR", name, error)
                continue
            old = previous.get(name, {})
            current = {}
            fresh = []
            for item in report["findings"]:
                path = item["path"]
                signature = (report["revision"], item["kind"], item["after"])
                current[path] = signature
                if old.get(path) != signature:
                    fresh.append(item)
                    print("ALERT", name, item["kind"], path, flush=True)
            for error in report["errors"]:
                prefix = error["path"]
                print("ERROR", name, prefix, error["message"])
                for path, signature in old.items():
                    if not prefix or path == prefix or path.startswith(prefix + "/"):
                        current.setdefault(path, signature)
            previous[name] = current
            if fresh:
                try:
                    notify(f"{name}: {len(fresh)} new or changed findings. See console.")
                except OSError:
                    pass  # The console alert has already been printed.
        if wait(interval):
            return


if __name__ == "__main__":
    try:
        popup(sys.argv[1])
    except Exception as error:
        print("Desktop notification unavailable:", error, file=sys.stderr)
