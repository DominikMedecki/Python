import unittest

from timer import Block, Timer


class TimerTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.timer = Timer([Block("Roll", 10, 2, 3)], lambda: self.now)

    def at(self, second):
        self.now = second
        cues = self.timer.tick()
        return self.timer.phase, self.timer.number, cues

    def test_two_rounds(self):
        self.timer.start()
        self.assertEqual(self.at(0), ("Round", 1, []))
        self.assertEqual(self.at(5), ("Round", 1, ["warning"]))
        self.assertEqual(self.at(6)[2], [])
        self.assertEqual(self.at(10), ("Rest", 1, ["bell"]))
        self.assertEqual(self.at(13), ("Round", 2, ["bell"]))
        self.assertEqual(self.at(18)[2], ["warning"])
        self.assertEqual(self.at(23), ("Finished", 2, ["bell"]))
        self.assertEqual(self.at(24)[2], [])

    def test_duplicate_pause_resume_reset(self):
        t = self.timer
        t.start()
        self.now = 2.5
        t.start()
        t.tick(pause=True)
        t.start()
        self.at(100)
        self.assertEqual(t.remaining, 8)
        t.resume()
        self.assertEqual(self.at(102.5)[2], ["warning"])
        self.assertEqual(self.at(107.5)[0], "Rest")
        t.reset()
        self.assertEqual(self.at(200), ("Ready", 1, []))
        self.assertEqual(t.remaining, 10)

    def test_short_zero_rest(self):
        self.timer = Timer([Block("Fast", 2, 2, 0)], lambda: self.now)
        self.assertEqual(self.timer.start(), [])
        self.assertEqual(self.at(1)[2], [])
        self.assertEqual(self.at(2), ("Round", 2, ["bell"]))
        self.assertEqual(self.at(4), ("Finished", 2, ["bell"]))

    def test_invalid(self):
        for values in [(0, 1, 0), (1, 0, 0), (1, 1, -1)]:
            with self.assertRaises(ValueError):
                Block("Roll", *values)

    def test_prepare_and_warning(self):
        self.timer = Timer(self.timer.blocks, lambda: self.now, ready=10, warning=3)
        self.timer.start()
        self.assertEqual(self.at(7), ("Ready", 1, []))
        self.assertEqual(self.at(10), ("Round", 1, ["bell"]))
        self.assertEqual(self.at(17), ("Round", 1, ["warning"]))

    def test_library(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from presets import Library, Session

        with TemporaryDirectory() as folder:
            path = Path(folder) / "presets.json"
            library = Library(path)
            session = Session(list(self.timer.blocks), 10, 4)
            library.change("A", session)
            self.assertEqual(Library(path).items["A"], session)
            library.change("B", session, old="A")
            self.assertEqual(Library(path).items, {"B": session})
            library.change("", old="B")
            self.assertEqual(Library(path).items, {})
            path.write_text("{bad")
            with self.assertRaises(ValueError):
                library.change("C", session)
            self.assertEqual(path.read_text(), "{bad")

    def test_workout(self):
        blocks = [Block("Warm-up", 5, 1, 60), Block("Sparring", 10, 2, 3)]
        self.timer = t = Timer(blocks, lambda: self.now)
        self.assertEqual(t.start(), ["warning"])
        self.assertEqual(t.block.name, "Warm-up")
        self.assertEqual(t.up_next(), "Sparring  /  Round 1")
        self.assertEqual(self.at(5), ("Round", 1, ["bell"]))
        self.assertEqual(t.block.name, "Sparring")
        self.assertEqual(self.at(10)[2], ["warning"])
        self.assertEqual(self.at(15), ("Rest", 1, ["bell"]))
        self.assertEqual(self.at(18), ("Round", 2, ["bell"]))
        self.assertEqual(self.at(23)[2], ["warning"])
        self.assertEqual(self.at(28), ("Finished", 2, ["bell"]))
        self.assertEqual((t.completed, t.training, t.resting), (3, 25, 3))

    def test_late_tick_and_paused_rest(self):
        self.timer = t = Timer(self.timer.blocks, lambda: self.now, ready=10)
        t.start()
        self.now = 21.5
        t.tick(pause=True)
        self.assertEqual((t.phase, t.remaining), ("Rest", 2))
        self.now += 100
        t.resume()
        self.assertEqual(self.at(123)[0], "Round")
        self.assertEqual(self.at(133)[0], "Finished")
        self.assertEqual((t.training, t.resting), (20, 3))

