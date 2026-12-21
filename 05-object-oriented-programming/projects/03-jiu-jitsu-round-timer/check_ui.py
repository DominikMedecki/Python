"""Optional interactive desktop smoke test. Uses a temporary preset file."""
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from unittest.mock import patch

from main import App, Library
from timer import Block


def verify(root):
    app = App(root)
    root.update()
    def layout():
        root.update_idletasks()
        labels = list(app.fonts)
        for widget in labels:
            assert widget.winfo_width() <= app.stage.winfo_width(), widget["text"]
        for a, b in zip(labels, labels[1:]):
            assert a.winfo_y() + a.winfo_height() <= b.winfo_y(), (a["text"], b["text"])
        return [(w.winfo_rootx(), w.winfo_rooty(), w.winfo_width(), w.winfo_height())
                for w in (app.time, app.action, app.reset_button)]

    def check_controls(parent):
        for child in parent.winfo_children():
            if child.winfo_ismapped():
                assert child.winfo_x() + child.winfo_width() <= parent.winfo_width(), child
                assert child.winfo_y() + child.winfo_height() <= parent.winfo_height(), child
                if child.winfo_class() in ("TButton", "TLabel", "TCheckbutton"):
                    assert child.winfo_width() >= child.winfo_reqwidth(), child["text"]
                check_controls(child)

    for size in ("960x760", "760x610"):
        root.geometry(size)
        root.update()
        for tab in range(3):
            app.tabs.select(tab)
            root.update()
            check_controls(app.panel)
        app.tabs.select(0)
        print(size, layout(), flush=True)
    app.action.focus_force()
    root.update()
    root.event_generate("<Tab>")
    root.update()
    assert root.focus_get() != app.action
    app.mute.set(True)
    with patch.object(app.sounds, "put") as put:
        for cue in ("warning", "bell", "finish"):
            app.sound(cue)
        put.assert_not_called()
    app.mute.set(False)
    cues = []
    play = app.sound

    def record(cue):
        cues.append(cue)
        play(cue)

    app.sound = record
    roll = Block("Roll", 10, 2, 3)
    app.fill_block(roll)
    app.manage("Save")
    app.manage("Load")
    assert app.settings().blocks == [roll]
    app.start()
    app.fullscreen(True)
    root.update()
    print("Fullscreen", layout()[0], flush=True)
    root.event_generate("<space>")
    root.update()
    assert app.timer.paused
    root.event_generate("<space>")
    root.event_generate("<Escape>")
    root.update()
    assert app.timer.running and not root.attributes("-fullscreen")

    def run_session():
        transitions = []
        baseline = layout()
        paused = False
        while app.timer.running:
            t = app.timer
            state = (t.block.name, t.phase, t.number)
            if not transitions or transitions[-1] != state:
                transitions.append(state)
            root.update()
            if not paused and t.block.name == "Roll" and t.phase == "Round" and t.remaining == 5:
                root.event_generate("<space>")
                root.update()
                assert t.paused
                assert layout() == baseline
                root.focus_force()
                root.update()
                root.event_generate("<space>")
                root.update()
                assert t.running
                paused = True
            assert layout() == baseline
            root.after(10)
        print(transitions, app.phase["text"], app.info["text"], flush=True)
        assert app.phase["text"] == "Finished"
        return transitions

    assert run_session() == [("Roll", "Round", 1), ("Roll", "Rest", 1),
                             ("Roll", "Round", 2)]
    print("Cues", cues, flush=True)
    assert cues == ["warning", "bell", "bell", "warning", "finish"]
    app.reset()
    warm = Block("Warm-up", 5, 1, 60)
    spar = Block("Sparring", 10, 2, 3)
    for block in (roll, warm):
        app.fill_block(block)
        app.edit("Add")
    app.edit("Up")
    app.edit("Down")
    app.edit("Remove")
    app.fill_block(spar)
    app.edit("Apply")
    app.fill_block(warm)
    app.edit("Add")
    app.edit("Up")
    app.manage("Save")
    app.edit("Remove")
    app.manage("Load")
    assert app.blocks == [warm, spar]
    app.start()
    assert run_session() == [("Warm-up", "Round", 1), ("Sparring", "Round", 1),
                             ("Sparring", "Rest", 1), ("Sparring", "Round", 2)]
    assert "00:25" in app.info["text"] and "00:03" in app.info["text"]
    app.reset()
    app.blocks.clear()
    app.fill_block(Block("Fast", 1, 2, 0))
    app.reduced.set(True)
    cues.clear()
    app.start()
    run_session()
    assert cues == ["bell", "finish"] and app.animation is None
    root.after(900, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    with TemporaryDirectory() as folder, patch(
        "main.Library", lambda: Library(Path(folder) / "presets.json")
    ), patch("main.simpledialog.askstring", side_effect=["Single", "Workout"]):
        verify(tk.Tk())



