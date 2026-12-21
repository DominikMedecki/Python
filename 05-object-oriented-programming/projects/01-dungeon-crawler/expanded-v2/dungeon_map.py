"""Seeded room layouts for the 800 by 600 playfield."""
from random import Random

import pygame


START = (0, 0)
DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))
KEY = pygame.Rect(384, 140, 32, 32)
DOOR = pygame.Rect(366, 110, 68, 84)
CHEST = pygame.Rect(384, 143, 32, 26)


def step(pos, direction):
    return pos[0] + direction[0], pos[1] + direction[1]


def distances(rooms, start):
    result = {start: 0}
    queue = [start]
    for pos in queue:
        for direction in DIRECTIONS:
            dest = step(pos, direction)
            if dest in rooms and dest not in result:
                result[dest] = result[pos] + 1
                queue.append(dest)
    return result


class Room:
    def __init__(self, exits, rng):
        self.exits = exits
        self.foes = []
        self.visited = False
        self.walls = []
        for y, dy in [(0, -1), (568, 1)]:
            self.walls.extend([pygame.Rect(0, y, 336, 32), pygame.Rect(464, y, 336, 32)])
            if (0, dy) not in exits:
                self.walls.append(pygame.Rect(336, y, 128, 32))
        for x, dx in [(0, -1), (768, 1)]:
            self.walls.extend([pygame.Rect(x, 32, 32, 204), pygame.Rect(x, 364, 32, 204)])
            if (dx, 0) not in exits:
                self.walls.append(pygame.Rect(x, 236, 32, 128))

        # Leave wide lanes between islands and reserve the centre for arrival.
        sites = [(x, y) for x in (136, 264, 536, 664) for y in (156, 300, 444)]
        rng.shuffle(sites)
        self.spawns = sites[:2]
        for x, y in sites[2:2+rng.randint(4, 8)]:
            w, h = rng.choice([(64, 64), (64, 96), (80, 64), (32, 96)])
            self.walls.append(pygame.Rect(x-w//2, y-h//2, w, h))


class Dungeon:
    def __init__(self, seed):
        self.seed = seed
        rng = Random(seed)
        cells = [START, (0, -1), (0, 1)]
        for _ in range(rng.randint(4, 7)):
            frontier = [step(p, d) for p in cells for d in DIRECTIONS
                        if step(p, d) not in cells]
            cells.append(rng.choice(frontier))
        self.rooms = {p: Room([d for d in DIRECTIONS if step(p, d) in cells], rng)
                      for p in cells}
        self.current = START
        self.rooms[START].visited = True
        self.has_key = False
        hops = distances(self.rooms, START)
        self.key_room = max(cells, key=hops.get)
        hops = distances(self.rooms, self.key_room)
        self.exit_room = max(cells[1:], key=hops.get)
        self.chest_room = rng.choice([p for p in cells[1:] if p not in (self.key_room, self.exit_room)])

    @property
    def room(self):
        return self.rooms[self.current]

    def cross(self, hero):
        x, y = hero.x, hero.y
        for dx, dy in self.room.exits:
            if ((dx == -1 and x <= 0) or (dx == 1 and x >= 768)
                    or (dy == -1 and y <= 0) or (dy == 1 and y >= 568)):
                self.current = step(self.current, (dx, dy))
                self.room.visited = True
                hero.x = 384 - dx * 344 if dx else x
                hero.y = 284 - dy * 244 if dy else y
                return
