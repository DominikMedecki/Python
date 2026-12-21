import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from monitor import KINDS


def summary(report):
    if not report:
        return "Never scanned"
    changes = len(report["findings"])
    errors = len(report["errors"])
    result = f"{changes} changes, {errors} errors" if changes or errors else "No changes detected"
    return f"{report['time']}    {result}"


class Dashboard:
    def __init__(self, root, monitor):
        self.root = root
        self.monitor = monitor
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.reports = []
        self.proposal = None
        root.title("File Integrity Monitor")
        root.geometry("1000x650")
        bar = ttk.Frame(root, padding=10)
        bar.pack(fill="x")
        self.selector = ttk.Combobox(bar, values=sorted(monitor.folders()), state="readonly")
        self.selector.current(0)
        self.selector.pack(side="left")
        self.selector.bind("<<ComboboxSelected>>", self.refresh)
        self.actions = []
        for label, command in [("Scan Now", self.scan), ("Review baseline", self.review),
                               ("Approve snapshot", self.approve), ("Refresh", self.refresh)]:
            button = ttk.Button(bar, text=label, command=command)
            button.pack(side="left", padx=5)
            self.actions.append(button)
        self.status = ttk.Label(root, padding=10)
        self.status.pack(fill="x")
        self.history = ttk.Combobox(root, state="readonly")
        self.history.pack(fill="x", padx=10)
        self.history.bind("<<ComboboxSelected>>", self.show)
        filters = ttk.Frame(root, padding=10)
        filters.pack(fill="x")
        self.filters = {}
        for kind in (*KINDS, "ERRORS"):
            flag = tk.BooleanVar(value=True)
            self.filters[kind] = flag
            ttk.Checkbutton(filters, text=kind.title(), variable=flag,
                            command=self.show).pack(side="left", padx=6)
        self.details = ScrolledText(root, wrap="char", padx=10, pady=10)
        self.details.pack(expand=True, fill="both", padx=10, pady=8)
        self.refresh()

    def render(self, lines):
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("end", "\n".join(lines))
        self.details.configure(state="disabled")

    def refresh(self, event=None):
        name = self.selector.get()
        self.reports = []
        try:
            revision = self.monitor.active(name)["revision"]
        except ValueError as error:
            revision = str(error)
        try:
            self.reports = self.monitor.history(name)
        except (ValueError, OSError) as error:
            messagebox.showerror("History unavailable", str(error))
        latest = self.reports[0] if self.reports else None
        self.status.configure(text=f"Active baseline    {revision}\nLast scan    {summary(latest)}")
        self.history.configure(values=[summary(r) for r in self.reports])
        if latest:
            self.history.current(0)
        else:
            self.history.set("No reports")
        self.show()

    def show(self, event=None):
        self.proposal = None
        self.actions[2].configure(state="disabled")
        if not self.reports:
            self.render(["Use Review baseline to inspect a snapshot."])
            return
        report = self.reports[self.history.current()]
        lines = [summary(report), "Report baseline    " + report["revision"], ""]
        for item in report["findings"]:
            if self.filters[item["kind"]].get():
                lines.append(f"{item['kind']:10} {item['path']}")
        if self.filters["ERRORS"].get():
            for e in report["errors"]:
                lines.append(f"ERROR {e['kind']} {e['path'] or '.'}  {e['message']}")
        self.render(lines)

    def run(self, operation, *args):
        self.selector.configure(state="disabled")
        self.history.configure(state="disabled")
        for button in self.actions:
            button.configure(state="disabled")
        self.status.configure(text="Working…")
        future = self.pool.submit(operation, self.selector.get(), *args)

        def finish():
            if not future.done():
                self.root.after(50, finish)
                return
            self.selector.configure(state="readonly")
            self.history.configure(state="readonly")
            for button in self.actions:
                button.configure(state="normal")
            self.refresh()
            try:
                result = future.result()
            except Exception as error:
                messagebox.showerror("Monitor", str(error))
                return
            if operation == self.monitor.review:
                self.preview(result)

        self.root.after(50, finish)

    def scan(self):
        self.run(self.monitor.scan)

    def review(self):
        self.run(self.monitor.review)

    def preview(self, proposal):
        self.proposal = proposal
        data = proposal["data"]
        lines = ["PROPOSED SNAPSHOT    " + proposal["fingerprint"], data["root"],
                 f"Exclusions: {data['exclude']}", f"Skipped links or special paths: {proposal['skipped']}",
                 "All differences from active baseline (filters ignored)"]
        for item in proposal["changes"]:
            lines.append(f"{item['kind']}  {item['path']}  {item['before']} -> {item['after']}")
        lines.append(f"Full snapshot ({len(data['files'])} files)")
        lines.extend(f"{h}  {path}" for path, h in sorted(data["files"].items()))
        self.render(lines)
        self.actions[2].configure(state="normal")

    def approve(self):
        if self.proposal and messagebox.askyesno("Approve baseline",
                "Approve this snapshot?\n" + self.proposal["fingerprint"]):
            self.run(self.monitor.approve, self.proposal)


def launch(monitor):
    monitor.folders()
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise ValueError(f"Tk desktop unavailable: {error}") from error
    Dashboard(root, monitor)
    root.mainloop()
