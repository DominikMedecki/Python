import sys
import tkinter as tk
from tkinter import font, ttk, messagebox, simpledialog
from threading import Thread, Event
from queue import Queue
from pathlib import Path

# Some IDE runners start with only the workspace root on the import path.
project_dir = str(Path(__file__).resolve().parent)
if sys.path[:1] != [project_dir]:
    sys.path.insert(0, project_dir)

from presets import Library, Session
from timer import Block, Timer, mmss  # pyright: ignore[reportMissingModuleSource]


BG = "#111417"
PANEL = "#1c2127"
INK = "#f4f8fa"
MUTED = "#b3bfcd"
TEAL = "#51e4bc"
AMBER = "#ffc265"
ACCENTS = {"Ready": AMBER, "Round": TEAL, "Rest": "#75baff", "Finished": "#c7a2ff"}
TONES = {
    "warning": [(1320, 100), (1550, 95)],
    "bell": [(740, 330)],
    "finish": [(523, 150), (659, 160), (784, 420)],
}


def play_sounds(queue, muted):
    try:
        import winsound
    except ImportError:
        return
    while True:
        cue = queue.get()
        for pitch, duration in TONES[cue]:
            if muted.is_set():
                break
            try:
                winsound.Beep(pitch, duration)
            except (RuntimeError, OSError):
                break


def style_widgets(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    root.option_add("*Font", "{Segoe UI} -14")
    style.configure(".", background=PANEL, foreground=INK, font=("Segoe UI", -14))
    style.configure("TLabel", foreground=MUTED)
    for name, base, hover, pressed, ink in (
        ("TButton", "#303943", "#414e5b", "#242c35", INK),
        ("Primary.TButton", TEAL, "#81f4d4", "#32b998", BG),
    ):
        style.configure(name, background=base, foreground=ink, padding=(10, 6),
                        width=0, font=("Segoe UI", -14, "bold"), anchor="center")
        style.map(name, background=[("disabled", "#252a30"), ("pressed", pressed),
                                    ("active", hover)],
                  foreground=[("disabled", "#85909e")])
        for option in ("bordercolor", "lightcolor", "darkcolor"):
            style.map(name, **{option: [("focus", "#ffffff"), ("!focus", PANEL)]})
    for name in ("TEntry", "TCombobox"):
        style.configure(name, fieldbackground=BG, insertcolor=INK, padding=5,
                        arrowcolor=INK, bordercolor="#455260", lightcolor=BG, darkcolor=BG)
        style.map(name, fieldbackground=[("readonly", BG)], foreground=[("readonly", INK)],
                  bordercolor=[("focus", TEAL)])
    style.map("TCheckbutton", background=[("active", "#35404b")])
    style.configure("TNotebook", borderwidth=0, tabmargins=0)
    style.configure("TNotebook.Tab", padding=(18, 6), bordercolor=PANEL,
                    lightcolor=PANEL, darkcolor=PANEL)
    style.map("TNotebook.Tab", background=[("selected", PANEL), ("active", "#35404b"),
                                           ("!selected", BG)],
              foreground=[("selected", TEAL), ("!selected", MUTED)])


def field(parent, label, value, width=9):
    box = ttk.Frame(parent)
    box.pack(side="left", padx=5)
    ttk.Label(box, text=label).pack(anchor="w")
    entry = ttk.Entry(box, width=width)
    entry.insert(0, value)
    entry.pack()
    return entry


def button(parent, label, command):
    widget = ttk.Button(parent, text=label, command=command)
    widget.pack(side="left", padx=3)
    return widget


class App:
    def __init__(self, root):
        self.root = root
        root.title("Jiu-Jitsu Round Timer")
        root.configure(bg=BG)
        root.geometry("960x760")
        root.minsize(760, 610)
        style_widgets(root)
        self.sounds = Queue()
        self.muted = Event()
        if sys.platform == "win32":
            Thread(target=play_sounds, args=(self.sounds, self.muted), daemon=True).start()
        self.timer = Timer([Block("Training", 300, 5, 60)])
        self.panel = ttk.Frame(root, padding=(18, 12))
        self.panel.pack(side="bottom", fill="x")
        controls = ttk.Frame(self.panel)
        controls.pack(fill="x", pady=(0, 12))
        self.action = ttk.Button(controls, style="Primary.TButton", command=self.primary)
        self.reset_button = ttk.Button(controls, text="Reset", command=self.reset)
        expand = ttk.Button(controls, text="Full screen   F11", command=lambda: self.fullscreen(True))
        for i, widget in enumerate((self.action, self.reset_button, expand)):
            controls.columnconfigure(i, weight=1, uniform="actions")
            widget.grid(row=0, column=i, padx=5, ipady=5, sticky="ew")

        self.tabs = ttk.Notebook(self.panel)
        self.tabs.pack(fill="x")
        workout, library, options = [ttk.Frame(self.tabs, padding=(0, 6)) for _ in range(3)]
        for page, title in zip((workout, library, options), ("Workout", "Presets", "Sound & display")):
            self.tabs.add(page, text=title)
        row = ttk.Frame(workout)
        row.pack(fill="x")
        self.blocks = []
        self.name = field(row, "Block name", "Training", 18)
        self.duration = field(row, "Round (s)", 300)
        self.count = field(row, "Rounds", 5)
        self.rest = field(row, "Rest (s)", 60)
        button(row, "Add", lambda: self.edit("Add"))
        button(row, "Apply edit", lambda: self.edit("Apply"))
        builder = ttk.Frame(workout)
        builder.pack(fill="x", pady=4)
        self.listbox = tk.Listbox(builder, height=3, exportselection=False,
                                  font=("Consolas", -14), bg=BG, fg=INK, bd=0,
                                  highlightbackground="#39434d", highlightcolor=TEAL,
                                  selectbackground=TEAL, selectforeground=BG)
        self.listbox.pack(side="left", expand=True, fill="x")
        self.listbox.bind("<<ListboxSelect>>", self.select)
        self.moves = []
        for action in ("Up", "Down", "Remove"):
            self.moves.append(button(builder, action, lambda a=action: self.edit(a)))
        self.select()
        self.hint = ttk.Label(workout, text="Single timer  /  Add a block to build a workout.")
        self.hint.pack()

        settings = ttk.Frame(options)
        settings.pack(pady=9)
        self.reduced = tk.BooleanVar()
        self.prepare = tk.BooleanVar()
        self.mute = tk.BooleanVar()
        ttk.Checkbutton(settings, text="Get ready", variable=self.prepare).pack(side="left")
        self.ready = field(settings, "Seconds", 10)
        self.warning = field(settings, "Warning (s)", 5)
        ttk.Checkbutton(settings, text="Mute", variable=self.mute).pack(side="left")
        self.mute.trace_add("write", lambda *_: self.muted.set() if self.mute.get()
                            else self.muted.clear())
        ttk.Checkbutton(settings, text="Reduce motion", variable=self.reduced,
                        command=lambda: self.animate(self.accent)).pack(side="left", padx=12)
        previews = ttk.Frame(options)
        previews.pack(pady=8)
        ttk.Label(previews, text="Preview").pack(side="left", padx=10)
        for cue in TONES:
            button(previews, cue.title(), lambda c=cue: self.sound(c))
        library = ttk.Frame(library)
        library.pack(pady=32)
        self.names = ttk.Combobox(library, state="readonly", width=22)
        self.names.pack(side="left")
        for action in ("Save", "Load", "Rename", "Delete"):
            button(library, action, lambda a=action: self.manage(a))
        self.refresh()
        root.bind("<Escape>", lambda event: self.fullscreen(False))
        root.bind("<F11>", lambda event: self.fullscreen(not root.attributes("-fullscreen")))
        # Handle Space before the focused button can activate its own command.
        root.bind_class("TrainingKeys", "<space>", self.space)
        self.bind_keys(root)
        self.stage = tk.Frame(root, bg=BG)
        self.stage.pack(expand=True, fill="both")
        self.stripe = tk.Frame(self.stage, bg=AMBER)
        self.stripe.place(relx=.5, rely=.05, anchor="center", relwidth=.16, height=4)
        self.phase, self.time, self.round, self.info = [
            tk.Label(self.stage, bg=BG, fg=INK, bd=0, padx=0, pady=0,
                     highlightthickness=0) for _ in range(4)]
        self.fonts = {}
        for widget, y in zip((self.phase, self.time, self.round, self.info),
                             (.14, .45, .77, .90)):
            face = "Consolas" if widget == self.time else "Segoe UI"
            self.fonts[widget] = font.Font(family=face, weight="bold", size=-14)
            widget.configure(font=self.fonts[widget])
            widget.place(relx=.5, rely=y, anchor="center")
        self.stage.bind("<Configure>", self.fit)
        self.last_display = None
        self.animation = None
        self.accent = AMBER
        self.update_timer()

    def primary(self):
        if self.timer.running or self.timer.paused:
            self.toggle()
        else:
            self.start()

    def fit(self, event=None):
        width, height = self.stage.winfo_width(), self.stage.winfo_height()
        if min(width, height) < 10:
            return
        for widget, fraction in zip(self.fonts, (.115, .49, .125, .085)):
            face = self.fonts[widget]
            size = max(10, int(height * fraction))
            face.configure(size=-size)
            # Reserve the widest time in this session, even across minute changes.
            sample = widget["text"]
            if widget == self.time:
                sample = "0" * self.digit_count
            scale = min(1, (width - 48) / max(1, face.measure(sample)),
                        height * fraction / face.metrics("linespace"))
            face.configure(size=-max(10, int(size * scale)))

    def animate(self, target, pulse=False):
        if self.animation is not None:
            self.root.after_cancel(self.animation)
            self.animation = None
        origin = self.accent
        self.accent = target

        def frame(step):
            ratio = step / 10
            rgb = []
            for i in (1, 3, 5):
                a, b = int(origin[i:i+2], 16), int(target[i:i+2], 16)
                rgb.append(round(a + (b - a) * ratio))
            color = "#%02x%02x%02x" % tuple(rgb)
            self.phase.config(fg=color)
            self.stripe.config(bg=color)
            growth = .06 * (1 - abs(2 * ratio - 1)) if pulse else 0
            self.stripe.place_configure(relwidth=.16 + growth)
            self.animation = self.root.after(22, frame, step + 1) if step < 10 else None

        frame(10 if self.reduced.get() else 0)

    def bind_keys(self, widget):
        widget.bindtags(("TrainingKeys", *widget.bindtags()))
        for child in widget.winfo_children():
            self.bind_keys(child)

    def space(self, event):
        if self.timer.running or self.timer.paused:
            self.toggle()
            return "break"

    def fullscreen(self, active):
        if active:
            self.panel.pack_forget()
            self.root.focus_set()
        else:
            self.panel.pack(side="bottom", fill="x", before=self.stage)
        self.root.attributes("-fullscreen", active)

    def sound(self, cue):
        if self.mute.get():
            return
        if sys.platform == "win32":
            self.sounds.put(cue)
        else:
            for index in range(len(TONES[cue])):
                self.root.after(index * 180, self.system_bell)

    def system_bell(self):
        if not self.mute.get():
            try:
                self.root.bell()
            except tk.TclError:
                pass

    def refresh(self):
        try:
            self.library = Library()
            self.names.config(values=sorted(self.library.items))
        except (ValueError, OSError) as error:
            self.library = None
            messagebox.showerror("Presets", str(error))

    def manage(self, action):
        if self.timer.running or self.timer.paused:
            messagebox.showinfo("Presets", "Reset or finish before changing presets.")
            return
        self.refresh()
        if self.library is None:
            return
        old = self.names.get()
        session = self.library.items.get(old)
        if action != "Save" and not session:
            messagebox.showinfo("Presets", "Select a saved name first.")
            return
        try:
            if action == "Load":
                self.load(session)
                return
            if action == "Delete":
                if not messagebox.askyesno("Delete", f"Delete {old}?"):
                    return
                self.library.change("", old=old)
                name = ""
            else:
                if action == "Save":
                    session = self.settings()
                name = simpledialog.askstring(action, "Name:")
                if name is None:
                    return
                name = name.strip()
                self.library.change(name, session, old if action == "Rename" else None)
            self.names.set(name)
            self.refresh()
        except (ValueError, OSError, KeyError) as error:
            messagebox.showerror("Presets", str(error))

    @staticmethod
    def fill(entry, value):
        entry.delete(0, "end")
        entry.insert(0, value)

    def read_block(self):
        return Block(self.name.get().strip(), self.seconds(self.duration),
                     self.seconds(self.count), self.seconds(self.rest))

    def edit(self, action):
        if self.timer.running or self.timer.paused:
            messagebox.showinfo("Workout", "Reset or finish before editing blocks.")
            return
        selection = self.listbox.curselection()
        if action != "Add" and not selection:
            messagebox.showinfo("Workout", "Select a block first.")
            return
        try:
            if action == "Add":
                self.blocks.append(self.read_block())
                index = len(self.blocks) - 1
            else:
                index = selection[0]
                if action == "Apply":
                    self.blocks[index] = self.read_block()
                elif action == "Remove":
                    self.blocks.pop(index)
                    index = min(index, len(self.blocks) - 1)
                else:
                    target = index + (1 if action == "Down" else -1)
                    if not 0 <= target < len(self.blocks):
                        return
                    self.blocks.insert(target, self.blocks.pop(index))
                    index = target
            self.show_blocks(index)
            self.timer = Timer(self.blocks or [self.timer.blocks[0]])
            self.render([])
        except ValueError as error:
            messagebox.showerror("Check block", str(error))

    def show_blocks(self, index):
        self.listbox.delete(0, "end")
        for i, block in enumerate(self.blocks, 1):
            self.listbox.insert("end", f"{i}. {block.name}   {block.repeats} x "
                                f"{mmss(block.duration)}   rest {mmss(block.rest)}")
        if self.blocks:
            self.listbox.selection_set(index)
            self.listbox.see(index)
            self.select()
            self.hint.config(text="Start and Save use the list. Select a row and Apply edit to change it.")
        else:
            self.select()
            self.hint.config(text="Single timer  /  Add a block to build a workout.")

    def select(self, event=None):
        selection = self.listbox.curselection()
        for i, widget in enumerate(self.moves):
            enabled = bool(selection) and (selection[0] > 0, selection[0] < len(self.blocks)-1, True)[i]
            widget.config(state="normal" if enabled else "disabled")
        if selection:
            self.fill_block(self.blocks[selection[0]])

    def fill_block(self, block):
        self.fill(self.name, block.name)
        self.fill(self.duration, block.duration)
        self.fill(self.count, block.repeats)
        self.fill(self.rest, block.rest)

    def load(self, session):
        self.blocks = session.blocks.copy() if len(session.blocks) > 1 else []
        self.show_blocks(0)
        self.fill_block(session.blocks[0])
        self.prepare.set(bool(session.ready))
        self.fill(self.ready, session.ready or 10)
        self.fill(self.warning, session.warning)
        self.timer = Timer(session.blocks, ready=session.ready, warning=session.warning)
        self.render([])

    @staticmethod
    def seconds(entry):
        try:
            return int(entry.get())
        except ValueError:
            raise ValueError("Use whole numbers for durations and round counts.") from None

    def settings(self):
        blocks = self.blocks.copy() or [self.read_block()]
        ready = self.seconds(self.ready) if self.prepare.get() else 0
        if self.prepare.get() and ready < 1:
            raise ValueError("Get-ready seconds must be positive when enabled.")
        return Session(blocks, ready, self.seconds(self.warning))

    def start(self):
        if self.timer.running or self.timer.paused:
            return
        try:
            session = self.settings()
            self.timer = Timer(session.blocks, ready=session.ready, warning=session.warning)
        except ValueError as error:
            messagebox.showerror("Check settings", str(error))
            return
        self.render(self.timer.start())

    def reset(self):
        self.timer.reset()
        self.render([])

    def toggle(self):
        if self.timer.running:
            self.render(self.timer.tick(pause=True))
        elif self.timer.paused:
            self.timer.resume()
            self.render([])

    def update_timer(self):
        self.render(self.timer.tick())
        self.root.after(50, self.update_timer)

    def render(self, cues):
        t = self.timer
        finished = t.phase == "Finished"
        for index, cue in enumerate(cues):
            self.sound("finish" if finished and index == len(cues) - 1 else cue)
        display = (t, t.phase, t.index, t.number, t.remaining, t.running, t.paused)
        if display == self.last_display:
            return
        previous = self.last_display
        self.last_display = display
        self.time.config(text=mmss(t.remaining))
        warning = t.phase == "Round" and t.block.duration >= t.warning >= t.remaining
        phase = "Get ready" if t.phase == "Ready" and (t.running or t.paused) else t.phase
        if warning:
            phase += "   /   Final warning"
        if t.paused:
            phase += "   /   Paused"
        self.phase.config(text=phase)
        accent = AMBER if warning else ACCENTS[t.phase]
        if previous is None or previous[:4] != display[:4] or self.accent != accent:
            self.animate(accent, "warning" in cues)
        self.time.config(fg=accent if warning or finished else INK)
        self.round.config(text=f"{t.block.name}   /   Round {t.number} of {t.block.repeats}")
        if finished:
            detail = (f"{t.completed} rounds completed   /   Training {mmss(t.training)}"
                      f"   /   Rest {mmss(t.resting)}")
        else:
            detail = "Next: " + t.up_next()
        self.info.config(text=detail, fg=MUTED)
        self.action.config(text="Pause" if t.running else "Resume" if t.paused else "Start")
        self.reset_button.config(state="normal" if t.running or t.paused or finished else "disabled")
        if previous is None or previous[0] != t:
            longest = max([t.ready] + [max(b.duration, b.rest) for b in t.blocks])
            self.digit_count = len(mmss(longest))
        self.fit()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()



