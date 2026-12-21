"""Countdown state independent of Tk. All durations are in seconds."""
from dataclasses import dataclass
from math import ceil
from time import monotonic


@dataclass(frozen=True)
class Block:
    name: str
    duration: int
    repeats: int
    rest: int

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Enter a block name.")
        for label, value, minimum in (
            ("Round duration", self.duration, 1),
            ("Rounds", self.repeats, 1),
            ("Rest", self.rest, 0),
        ):
            if type(value) is not int or value < minimum:
                raise ValueError(f"{label} must be a whole number of at least {minimum}.")


def mmss(seconds):
    return f"{seconds // 60:02}:{seconds % 60:02}"


class Timer:
    def __init__(self, blocks, clock=monotonic, warning=5, ready=0):
        self.blocks = tuple(blocks)
        self.clock = clock
        self.warning = warning
        self.ready = ready
        self.reset()

    @property
    def block(self):
        return self.blocks[self.index]

    def reset(self):
        self.index = 0
        self.number = 1
        self.phase = "Ready"
        self.remaining = self.ready or self.block.duration
        self.running = self.paused = False
        self.completed = self.training = self.resting = 0

    def start(self):
        if self.running or self.paused or self.phase != "Ready":
            return []
        self.running = True
        self.deadline = self.clock()
        self._enter("Ready" if self.ready else "Round", self.remaining)
        return self.tick()

    def _enter(self, phase, seconds):
        self.phase = phase
        # Anchor to the last boundary so delayed UI updates never extend a round.
        self.deadline += seconds
        self.warned = seconds < self.warning

    def _advance(self):
        block = self.block
        if self.phase == "Round":
            self.completed += 1
            self.training += block.duration
            if self.number == block.repeats:
                if self.index + 1 == len(self.blocks):
                    self.phase = "Finished"
                    self.running = False
                    self.remaining = 0
                    return
                self.index += 1
                self.number = 1
            elif block.rest:
                self._enter("Rest", block.rest)
                return
            else:
                self.number += 1
        elif self.phase == "Rest":
            self.resting += block.rest
            self.number += 1
        self._enter("Round", self.block.duration)

    def tick(self, pause=False):
        cues = []
        now = self.clock()
        while self.running:
            left = self.deadline - now
            if left <= 0:
                cues.append("bell")
                self._advance()
                continue
            self.remaining = ceil(left)
            if self.phase == "Round" and not self.warned and left <= self.warning:
                self.warned = True
                cues.append("warning")
            if pause:
                self.frozen = left
                self.running, self.paused = False, True
            break
        return cues

    def resume(self):
        if self.paused:
            self.deadline = self.clock() + self.frozen
            self.running, self.paused = True, False

    def up_next(self):
        if self.phase == "Ready":
            return f"{self.block.name}  /  Round 1"
        if self.number < self.block.repeats:
            if self.phase == "Round" and self.block.rest:
                return f"Rest {mmss(self.block.rest)}"
            return f"{self.block.name}  /  Round {self.number + 1}"
        if self.index + 1 < len(self.blocks):
            return f"{self.blocks[self.index + 1].name}  /  Round 1"
        return "Finish"

