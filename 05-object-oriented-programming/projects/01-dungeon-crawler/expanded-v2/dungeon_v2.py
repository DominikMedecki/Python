from room_art import draw_room, draw_key
import secrets
from dungeon_map import Dungeon, START, KEY, DOOR, CHEST, step
import math
from dataclasses import dataclass
import json
import importlib
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"

try:
    pygame = importlib.import_module("pygame")
except ModuleNotFoundError as error:
    if error.name != "pygame":
        raise
    raise SystemExit("pygame is not installed. Install it with: python -m pip install pygame") from error

pygame.init()

WIDTH = 800
HEIGHT = 600
FPS = 60
SHIELD_COOLDOWN_MS = 2000

window = pygame.display.set_mode((WIDTH, HEIGHT))
screen = pygame.Surface((WIDTH, HEIGHT)).convert()
pygame.display.set_caption("Dungeon Crawler")
clock = pygame.time.Clock()

running = True


@dataclass(frozen=True)
class Swing:
    damage: int
    windup: int
    sweep: int
    recovery: int
    arc: int
    color: tuple

    @property
    def duration(self):
        return self.windup + self.sweep + self.recovery

    def phase(self, ms):
        return max(0, min(1, (ms - self.windup) / self.sweep))


# Signed arcs give the two attacks opposite directions. Times are milliseconds.
QUICK = Swing(15, 55, 145, 110, -136, (108, 225, 255))
HEAVY = Swing(19, 300, 240, 260, 210, (255, 166, 52))


SKILLS = {
    "Combat": [("Swordcraft", "+4 sword damage"), ("Guard", "1.5s shield cooldown"),
               ("Executioner", "+10 heavy damage")],
    "Magic": [("Alchemy", "Potions heal 50 HP"), ("Frost Nova", "Q to burst for 30 damage"),
              ("Deep Freeze", "Nova stuns for 2s")],
    "Physical": [("Vitality", "+25 maximum HP"), ("Agility", "+1 movement speed"),
                 ("Lockpicking", "F opens locked chests")],
}

enemy_sprite = pygame.transform.scale(pygame.image.load(ASSETS / "enemy.png").convert_alpha(), (32, 32))


enemy_font = pygame.font.SysFont("Verdana", 10, bold=True)


class Enemy:
    WINDUP = 360
    RECOVERY = 180

    def __init__(self, x, y, level):
        self.rect = pygame.Rect(x, y, 32, 32)
        self.level = level
        self.max_health = 30 + 4*(level-1)
        self.health = self.max_health
        self.cooldown = 800
        self.frozen = 0
        self.attack_ms = 0
        self.aim = pygame.Vector2(0, 1)

    def get_rect(self):
        return self.rect

    def take_hit(self, damage, source):
        self.health = max(0, self.health - damage)

    def update(self, hero, dt):
        self.frozen = max(0, self.frozen - dt)
        if self.frozen:
            return
        self.cooldown = max(0, self.cooldown - dt)
        delta = pygame.Vector2(hero.get_rect().center) - self.rect.center
        if self.attack_ms:
            previous = self.attack_ms
            self.attack_ms = max(0, previous - dt)
            if previous > self.RECOVERY >= self.attack_ms:
                if delta.length() <= 34 and delta.dot(self.aim) >= 0:
                    hero.take_hit(7 + self.level, self.rect.center)
            return
        if delta.length() <= 27:
            if not self.cooldown:
                self.aim = delta.normalize() if delta else pygame.Vector2(0, 1)
                self.attack_ms = self.WINDUP + self.RECOVERY
                self.cooldown = 1200
        elif delta.length() < 225:
            for dx, dy in [(int(math.copysign(1, delta.x)) if delta.x else 0, 0),
                           (0, int(math.copysign(1, delta.y)) if delta.y else 0)]:
                candidate = self.rect.move(dx, dy)
                if candidate.collidelist(hero.walls) == -1:
                    self.rect = candidate

    def draw(self, surface):
        center = pygame.Vector2(self.rect.center)
        image = enemy_sprite
        if self.attack_ms > self.RECOVERY:
            charge = 1 - (self.attack_ms - self.RECOVERY) / self.WINDUP
            center -= self.aim * (5 * charge)
            image = enemy_sprite.copy()
            image.fill((round(105*charge), 15, 0), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.circle(surface, "#ff9452", center, 19-round(5*charge), 1)
        elif self.attack_ms:
            center += self.aim * (8*self.attack_ms/self.RECOVERY)
        surface.blit(image, image.get_rect(center=center))

    def draw_overlay(self, surface, occupied):
        if 0 < self.attack_ms <= self.RECOVERY:
            phase = 1 - self.attack_ms/self.RECOVERY
            origin = pygame.Vector2(self.rect.center)
            for radius in (17, 22, 27):
                arc = [origin + self.aim.rotate(phase*95-82+i*5)*radius for i in range(14)]
                pygame.draw.lines(surface, "#ff573d", False, arc, 4)
                pygame.draw.lines(surface, "#ffe4a3", False, arc, 1)
        label = enemy_font.render(f"Lv{self.level}", True, "#9ef3ff" if self.frozen else gold)
        plate = pygame.Rect(0, 0, label.get_width()+43, 16)
        plate.midbottom = self.rect.centerx, self.rect.top-7
        plate.clamp_ip(surface.get_rect())
        if plate.top < 50 or plate.collidelist(occupied) >= 0:
            plate.top = self.rect.bottom+7
        if plate.bottom > HEIGHT or plate.collidelist(occupied) >= 0:
            plate.midleft = self.rect.right+6, self.rect.centery
            if plate.right > WIDTH:
                plate.right = self.rect.left-6
        occupied.append(plate)
        pygame.draw.rect(surface, "#100d19", plate, border_radius=4)
        surface.blit(label, (plate.left+3, plate.centery-label.get_height()//2))
        bar = pygame.Rect(plate.right-36, plate.y+5, 32, 6)
        surface.fill("#582238", bar)
        bar.width = max(1, round(32*self.health/self.max_health))
        surface.fill("#ed3557", bar)
        surface.fill("#ff9a89", (bar.x,bar.y,bar.width,2))


class Player:
    def __init__(self):
        self.health = 100
        self.max_health = 100
        self.potions = 3
        self.facing = pygame.Vector2(0, 1)
        self.guard_held = False
        self.guard_ms = 0
        self.lift = 0.0
        self.block_flash = 0
        self.swing = None
        self.elapsed = 0
        self.hit = []
        self.x = 384
        self.y = 284
        self.width = 32
        self.height = 32
        self.speed = 5
        self.level, self.xp, self.floor = 1, 0, 0
        self.ranks = dict.fromkeys(SKILLS, 0)
        self.dungeon = None
        self.practice_foes = []
        self.opened = False
        self.nova_ms = self.message_ms = 0
        self.message = ""
        self.colour = (50, 200, 100)
        self.image = pygame.image.load(ASSETS / "player.png").convert_alpha()
        self.image = pygame.transform.scale(
            self.image, (self.width, self.height)
        )

        right = pygame.image.load(ASSETS / "player_right.png").convert_alpha()
        self.poses = {
            "down": self.image,
            "up": pygame.image.load(ASSETS / "player_up.png").convert_alpha(),
            "right": right,
            "left": pygame.transform.flip(right, True, False),
        }
        self.bubbles_ms = 0

    @property
    def points(self):
        return self.level - 1 - sum(self.ranks.values())

    def learn(self, branch):
        rank = self.ranks[branch]
        if self.points <= 0 or rank >= len(SKILLS[branch]):
            return
        self.ranks[branch] += 1
        if branch == "Physical":
            if rank == 0:
                self.max_health += 25
                self.health += 25
            elif rank == 1:
                self.speed += 1

    @property
    def move_speed(self):
        return round(self.speed * 0.6) if self.blocking else self.speed

    @property
    def guard_duration(self):
        return 1500 if self.ranks["Combat"] >= 2 else SHIELD_COOLDOWN_MS

    @property
    def walls(self):
        return self.dungeon.room.walls if self.dungeon else walls

    @property
    def foes(self):
        return self.dungeon.room.foes if self.dungeon else self.practice_foes

    def enter_floor(self):
        self.floor += 1
        self.x, self.y = 384, 284
        self.dungeon = Dungeon(secrets.randbits(63))
        for pos, room in self.dungeon.rooms.items():
            count = 2 if pos in (self.dungeon.key_room, self.dungeon.exit_room) else 1
            room.foes = [Enemy(x-16, y-16, self.floor) for x, y in room.spawns[:count]]
        self.opened = False
        self.potions = max(1, self.potions)
        self.message = f"Dungeon {self.floor}   /   Find the golden key"
        self.message_ms = 1600

    def near(self, obj):
        return self.get_rect().inflate(64, 64).colliderect(obj)

    def interact(self):
        dungeon = self.dungeon
        if not dungeon:
            self.enter_floor()
        elif dungeon.current == dungeon.exit_room and self.near(DOOR):
            if dungeon.has_key:
                self.enter_floor()
            else:
                self.message = "Door locked   /   Find the golden key"
                self.message_ms = 1500
        elif dungeon.current == dungeon.chest_room and not self.opened and self.near(CHEST):
            if self.ranks["Physical"] < 3:
                self.message = "Locked   /   Learn Lockpicking"
            else:
                self.opened = True
                self.potions = 3
                self.health = self.max_health
                self.message = "Chest opened   /   Health and potions restored"
            self.message_ms = 1800

    def cast(self):
        if self.ranks["Magic"] < 2 or self.nova_ms:
            return
        self.nova_ms = 5000
        for foe in self.foes:
            if pygame.Vector2(foe.rect.center).distance_to(self.get_rect().center) <= 100:
                foe.take_hit(30, self.get_rect().center)
                if self.ranks["Magic"] == 3:
                    foe.frozen = 2000

    def update_floor(self, dt):
        dungeon = self.dungeon
        if (dungeon and dungeon.current == dungeon.key_room and not dungeon.has_key
                and self.get_rect().colliderect(KEY)):
            dungeon.has_key = True
            self.message = "Key found   /   Find the exit"
            self.message_ms = 1800
        self.nova_ms = max(0, self.nova_ms - dt)
        self.message_ms = max(0, self.message_ms - dt)
        for foe in self.foes[:]:
            if foe.health:
                foe.update(self, dt)
                continue
            self.foes.remove(foe)
            reward = 30 if foe.level >= self.level else 0
            self.xp += reward
            self.message = f"+{reward} XP"
            if self.xp >= 90:
                self.xp -= 90
                self.level += 1
                self.message = f"Level {self.level}   /   +1 skill point"
            self.message_ms = 1500
        if not self.health:
            self.health = self.max_health
            self.x, self.y = 400, 300
            self.message = "Revived   /   Dungeon progress kept"
            self.message_ms = 1800

    def turn(self, direction):
        if not direction:
            return
        if abs(direction.x) > abs(direction.y):
            pose = "right" if direction.x > 0 else "left"
        else:
            pose = "down" if direction.y > 0 else "up"
        self.image = self.poses[pose]
        self.facing = direction.normalize()

    @property
    def blocking(self):
        return self.guard_held and self.swing is None and self.guard_ms == 0

    def take_hit(self, damage, source):
        offset = pygame.Vector2(source) - self.get_rect().center
        # The shield covers 45 degrees either side of the facing direction.
        if self.blocking and offset and self.facing.dot(offset) >= abs(self.facing.cross(offset)):
            self.guard_ms = self.guard_duration
            self.block_flash = 120
            return
        self.health = max(0, self.health - damage)

    def update_guard(self, dt):
        self.guard_ms = max(0, self.guard_ms - dt)
        self.lift = min(1.0, self.lift + dt / 110) if self.blocking else 0.0
        self.block_flash = max(0, self.block_flash - dt)

    def draw_shield(self, screen):
        center = pygame.Vector2(self.get_rect().center) + self.facing * (8 + 4*self.lift)
        center.y += 5 * (1 - self.lift)
        x, y = round(center.x), round(center.y)
        def crest(color, w, h):
            pygame.draw.polygon(screen, color, [(x-w,y-h+2), (x,y-h), (x+w,y-h+2),
                (x+w,y+2), (x+w//2,y+h-2), (x,y+h), (x-w//2,y+h-2), (x-w,y+2)])
        crest("#130e20", 8, 9)
        crest("#ffdb84", 7, 8)
        crest("#ecffff" if self.block_flash else "#235089", 5, 6)
        pygame.draw.polygon(screen, "#83faff", [(x,y-4),(x+3,y),(x,y+4),(x-3,y)])
        pygame.draw.line(screen, "#ffffff", (x,y-2), (x,y))


    def draw_bubbles(self, screen):
        if self.bubbles_ms <= 0:
            return
        layer = pygame.Surface((64, 80), pygame.SRCALPHA)
        for i in range(14):
            progress = (950 - self.bubbles_ms - i * 27) / 599
            if not 0 < progress < 1:
                continue
            x = 32 + (-1 if i % 2 else 1) * (9 + i % 5 * 3)
            x += round(3 * math.sin(i + progress * 6))
            y = round(60 - progress * (38 + i % 4 * 5))
            radius = 2 + i % 3
            alpha = round(255 * min(1, progress * 6, (1-progress) * 4))
            pygame.draw.circle(layer, (255, 24, 58, alpha//5), (x,y), radius+2)
            pygame.draw.circle(layer, (235, 12, 45, alpha), (x,y), radius)
            pygame.draw.circle(layer, (255, 118, 130, alpha), (x,y), radius, 1)
            pygame.draw.circle(layer, (255, 232, 227, alpha), (x-1,y-1), 1)
        screen.blit(layer, (self.x-16, self.y-32))

    def attack(self, swing):
        if self.swing is None and not self.blocking:
            self.swing_axis = self.facing.copy()
            self.swing = swing
            self.elapsed = 0
            self.hit.clear()

    def update_attack(self, dt, targets=()):
        swing = self.swing
        if not swing:
            return
        previous = self.elapsed
        self.elapsed += dt
        if previous < swing.windup + swing.sweep and self.elapsed >= swing.windup:
            # Sweep the intervening angles even if a frame was skipped.
            start = (swing.phase(previous) - 0.5) * swing.arc
            end = (swing.phase(self.elapsed) - 0.5) * swing.arc
            for target in targets:
                if target in self.hit:
                    continue
                offset = pygame.Vector2(target.get_rect().center) - self.get_rect().center
                angle = (self.swing_axis.angle_to(offset) + 180) % 360 - 180
                if offset.length() <= 30 and min(start, end)-8 <= angle <= max(start, end)+8:
                    bonus = 4 if self.ranks["Combat"] else 0
                    if swing is HEAVY and self.ranks["Combat"] == 3:
                        bonus += 10
                    target.take_hit(swing.damage + bonus, self.get_rect().center)
                    self.hit.append(target)
        if self.elapsed >= swing.duration:
            self.swing = None
            self.hit.clear()

    def draw(self, screen):
        swing = self.swing
        if not swing:
            visible = self.blocking or self.block_flash > 0
            behind = visible and self.facing.y < -0.8
            if behind:
                self.draw_shield(screen)
            screen.blit(self.image, (self.x, self.y))
            if visible and not behind:
                self.draw_shield(screen)
            return

        phase = swing.phase(self.elapsed)
        wind = min(1, self.elapsed / swing.windup)
        rest = max(0, (self.elapsed - swing.windup - swing.sweep) / swing.recovery)
        angle = swing.arc * (phase - 0.5 * wind - 0.32 * rest)
        axis = self.swing_axis.rotate(angle)
        side = axis.rotate(90)
        lean = (-3 * wind + 8 * phase) * (1 - rest)
        center = pygame.Vector2(self.get_rect().center) + self.swing_axis * lean
        screen.blit(self.image, self.image.get_rect(center=center))

        # A tapered crescent follows the blade and dissipates during recovery.
        if phase and rest < 0.6:
            trail = pygame.Surface((112, 112), pygame.SRCALPHA)
            length = min(phase, 0.55) * (1 - rest / 0.6)
            for i in range(24):
                u = i / 24
                direction = self.swing_axis.rotate(angle - swing.arc * length * (1-u))
                next_dir = self.swing_axis.rotate(angle - swing.arc * length * (1-u-1/24))
                inner = 28 - u * (10 if swing is HEAVY else 6)
                origin = pygame.Vector2(56, 56)
                color = (*swing.color, int(200 * u * (1-rest/0.6)))
                pygame.draw.polygon(trail, color, [origin + direction * inner,
                    origin + direction * 28, origin + next_dir * 28, origin + next_dir * inner])
                pygame.draw.line(trail, (*swing.color, int(255*u)), origin + direction*28,
                                 origin + next_dir*28, 2)
            screen.blit(trail, trail.get_rect(center=center))

        def point(distance, width=0):
            return center + axis * (4 + distance * 0.52) + side * (width * 0.65)

        def shape(color, *points):
            pygame.draw.polygon(screen, color, [point(*p) for p in points])

        shape("#111022", (15,-5), (38,-5), (49,0), (38,5), (15,5))
        shape("#edfaff", (16,-3), (38,-3), (46,0), (16,0))
        shape("#88a6cf", (16,0), (46,0), (38,3), (16,3))
        pygame.draw.line(screen, "#462138", point(7), point(16), 3)
        pygame.draw.line(screen, "#ffcb62", point(16,-7), point(16,7), 2)
        pygame.draw.circle(screen, swing.color, point(16), 2)
        pygame.draw.circle(screen, "#ffdc8c", point(8), 2)

    def move(self, walls):
        keys = pygame.key.get_pressed()

        direction = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a],
                                   keys[pygame.K_s] - keys[pygame.K_w])
        self.turn(direction)

        # Horizontal movement
        old_x = self.x

        if keys[pygame.K_a]:
            self.x -= self.move_speed
        if keys[pygame.K_d]:
            self.x += self.move_speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.x = old_x
                break

        # Vertical movement
        old_y = self.y

        if keys[pygame.K_w]:
            self.y -= self.move_speed
        if keys[pygame.K_s]:
            self.y += self.move_speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.y = old_y
                break

        # Window boundaries
        self.x = max(0, min(self.x, WIDTH - self.width))
        self.y = max(0, min(self.y, HEIGHT - self.height))

    def get_rect(self):
        return pygame.Rect(
            self.x, self.y, self.width, self.height
    )
    
    def heal(self):
        if self.health <= 0 or self.potions <= 0:
            return

        self.bubbles_ms = 950
        if self.health >= self.max_health:
            return
        self.health = min(self.max_health, self.health + (50 if self.ranks["Magic"] else 30))
        self.potions -= 1


walls = [
    pygame.Rect(150, 100, 500, 32),
    pygame.Rect(150, 100, 32, 200),
    pygame.Rect(618, 100, 32, 200),
    pygame.Rect(300, 400, 200, 32)
]

hud_frame = pygame.image.load(ASSETS / "hud.png").convert_alpha()
potion_icon = pygame.image.load(ASSETS / "potion.png").convert_alpha()
potion_icon = pygame.transform.smoothscale(potion_icon, (44, 44))
empty_icon = pygame.transform.grayscale(potion_icon)
hud_font = pygame.font.SysFont("Georgia", 16, bold=True)
gold = (255, 220, 143)


def hud_text(screen, text, center, color):
    label = hud_font.render(text, True, color)
    rect = label.get_rect(center=center)
    screen.blit(hud_font.render(text, True, (18, 12, 24)), rect.move(1, 2))
    screen.blit(label, rect)


HUD_RECT = pygame.Rect((WIDTH - 368)//2, HEIGHT - 72, 368, 64)
POTION_RECT = pygame.Rect(HUD_RECT.x + 254, HUD_RECT.y + 8, 104, 48)


def draw_hud(screen, player):
    panel = pygame.Surface((368, 64), pygame.SRCALPHA)
    for inset, color in enumerate(("#100e18", "#87502f", gold, "#452633", "#15111e")):
        pygame.draw.rect(panel, color, panel.get_rect().inflate(-2*inset, -2*inset),
                         border_radius=12-inset)
    panel.blit(hud_frame, (10, 8))
    width = round(188 * player.health / player.max_health)
    if width > 0:
        panel.fill("#b41c41", (52, 20, width, 24))
        panel.fill("#e83650", (52, 20, width, 10))
        panel.fill("#ff8382", (52, 20, width, 2))
        panel.fill("#761630", (52, 41, width, 3))
    hud_text(panel, f"{player.health} / {player.max_health}", (146, 31), "#fff5db")

    panel.blit(potion_icon if player.potions else empty_icon, (260, 10))
    hud_text(panel, f"x{player.potions}", (312, 31), gold)
    pygame.draw.rect(panel, gold, (328, 21, 17, 22), 1, border_radius=3)
    hud_text(panel, "I", (336, 31), gold)

    bounds = HUD_RECT
    if bounds.colliderect(player.get_rect()):
        panel.set_alpha(120)
    screen.blit(panel, bounds)
    if player.guard_ms:
        bar = pygame.Rect(0, 0, 150, 30)
        bar.midbottom = (bounds.centerx, bounds.top - 4)
        pygame.draw.rect(screen, "#15111e", bar, border_radius=6)
        pygame.draw.rect(screen, gold, bar, 1, border_radius=6)
        ready = max(0, 1 - player.guard_ms / player.guard_duration)
        screen.fill("#83faff", (bar.x + 5, bar.bottom - 6, round(140 * ready), 3))
        seconds = math.ceil(player.guard_ms / 100) / 10
        hud_text(screen, f"Shield  {seconds:.1f}s", (bar.centerx, bar.centery - 3), gold)



SAVE = ASSETS.parent / "save.json"
background = pygame.transform.smoothscale(
    pygame.image.load(ASSETS / "grotto.png").convert(), (WIDTH, HEIGHT))
avatar = pygame.transform.scale(pygame.image.load(ASSETS / "player.png"), (96, 96))
title_font = pygame.font.SysFont("Georgia", 44, bold=True)
button_font = pygame.font.SysFont("Georgia", 20, bold=True)
sizes = [(800, 600), (960, 720), (1024, 768), (1280, 960)]
size_index = 0
fullscreen = False
smooth = True
player = None
game_state = "menu"
selected = 0
notice = ""


def save_run():
    data = {"player": [player.x, player.y, player.health, player.potions],
            "guard_ms": player.guard_ms, "level": player.level, "xp": player.xp,
            "ranks": player.ranks, "floor": player.floor, "opened": player.opened,
            "nova_ms": player.nova_ms,
            "map": None}
    dungeon = player.dungeon
    if dungeon:
        data["map"] = {
            "seed": dungeon.seed, "current": dungeon.current, "key": dungeon.has_key,
            "rooms": [{"pos": pos, "visited": room.visited,
                       "foes": [[e.rect.x, e.rect.y, e.health, e.cooldown, e.frozen,
                                 e.attack_ms, list(e.aim)]
                                for e in room.foes]}
                      for pos, room in dungeon.rooms.items()]}
    temp = SAVE.with_suffix(".tmp")
    temp.write_text(json.dumps(data), encoding="utf-8")
    temp.replace(SAVE)


def load_run():
    data = json.loads(SAVE.read_text(encoding="utf-8"))
    hero = Player()
    if not isinstance(data, dict):
        raise ValueError
    hero.level = data.get("level", 1)
    hero.floor = data.get("floor", 0)
    hero.xp = data.get("xp", 0)
    hero.nova_ms = data.get("nova_ms", 0)
    hero.opened = data.get("opened", False)
    if not all(type(v) is int for v in (hero.level, hero.floor, hero.xp, hero.nova_ms)):
        raise ValueError
    if not (1 <= hero.level <= hero.floor+1 and 0 <= hero.xp < 90 and 0 <= hero.nova_ms <= 5000):
        raise ValueError
    ranks = data.get("ranks", hero.ranks.copy())
    if not isinstance(ranks, dict) or set(ranks) != set(SKILLS):
        raise ValueError
    for branch, count in ranks.items():
        if type(count) is not int or not 0 <= count <= 3 or count > hero.points:
            raise ValueError
        for _ in range(count):
            hero.learn(branch)
    saved = data.get("map")
    if saved is not None:
        dungeon = hero.dungeon = Dungeon(saved["seed"])
        dungeon.current = tuple(saved["current"])
        dungeon.has_key = saved["key"]
        if dungeon.current not in dungeon.rooms or not hero.floor:
            raise ValueError
        for record in saved["rooms"]:
            room = dungeon.rooms[tuple(record["pos"])]
            room.visited = record["visited"]
            for x, y, hp, delay, frozen, *attack in record["foes"]:
                if not all(type(v) is int for v in (x, y, hp, delay, frozen)):
                    raise ValueError
                foe = Enemy(x, y, hero.floor)
                if not (0 < hp <= foe.max_health and 0 <= x <= 768 and 0 <= y <= 568):
                    raise ValueError
                foe.health, foe.cooldown, foe.frozen = hp, delay, frozen
                if attack:
                    remaining, aim = attack
                    if type(remaining) is not int or not 0 <= remaining <= Enemy.WINDUP + Enemy.RECOVERY:
                        raise ValueError
                    foe.attack_ms = remaining
                    foe.aim = pygame.Vector2(aim).normalize()
                room.foes.append(foe)
    hero.x, hero.y, hero.health, hero.potions = data["player"]
    hero.guard_ms = data.get("guard_ms", 0)
    if type(hero.guard_ms) is not int or not 0 <= hero.guard_ms <= SHIELD_COOLDOWN_MS:
        raise ValueError
    if type(hero.potions) is not int or not 0 <= hero.potions <= 3:
        raise ValueError
    if not all(type(v) is int for v in (hero.x, hero.y, hero.health)):
        raise ValueError
    if not (0 <= hero.x <= WIDTH-32 and 0 <= hero.y <= HEIGHT-32
            and 0 < hero.health <= hero.max_health):
        raise ValueError
    if hero.floor and saved is None:
        # Legacy single-room saves start a new layout on the same floor.
        hero.floor -= 1
        hero.enter_floor()
    return hero


def entries():
    if game_state == "options":
        w, h = sizes[size_index]
        return ["Fullscreen" if fullscreen else "Windowed",
                "Desktop resolution" if fullscreen else f"{w} x {h}",
                "Smooth scaling" if smooth else "Pixel scaling", "Back"]
    return ["Resume" if player else "Play", "Options", "Save Game", "Load Game", "Exit"]


def enabled(i):
    if game_state == "options":
        return not (i == 1 and fullscreen)
    return not ((i == 2 and player is None) or (i == 3 and not SAVE.is_file()))


def change_state(state):
    global game_state, selected, notice
    game_state, selected, notice = state, 0, ""


def activate(i):
    global player, running, notice, fullscreen, size_index, window, smooth
    if not enabled(i):
        return
    notice = ""
    if game_state == "options":
        if i == 3:
            change_state("menu")
        elif i == 2:
            smooth = not smooth
        else:
            old = fullscreen, size_index
            if i == 0:
                fullscreen = not fullscreen
            else:
                size_index = (size_index + 1) % len(sizes)
            try:
                window = (pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                          if fullscreen else pygame.display.set_mode(sizes[size_index]))
            except pygame.error:
                fullscreen, size_index = old
                notice = "Display mode unavailable"
        return
    if i == 0:
        if player is None:
            player = Player()
        change_state("playing")
    elif i == 1:
        change_state("options")
    elif i == 2:
        try:
            save_run()
            notice = "Game saved"
        except OSError:
            notice = "Could not write save file"
    elif i == 3:
        try:
            player = load_run()
            change_state("playing")
        except (OSError, ValueError, KeyError, TypeError):
            notice = "Could not read save file"
    else:
        running = False


def button(i):
    return pygame.Rect(60, 242 + i * 57, 260, 46)


def lettering(face, text, center, color):
    label = face.render(text, True, color)
    rect = label.get_rect(center=center)
    screen.blit(face.render(text, True, "#090817"), rect.move(1, 2))
    screen.blit(label, rect)


def draw_menu():
    screen.blit(background, (0, 0))
    for radius, color in [(45, "#542f32"), (43, gold), (41, "#16162d")]:
        pygame.draw.circle(screen, color, (190, 75), radius)
    screen.blit(avatar, avatar.get_rect(center=(190, 75)))
    heading = ("VIDEO", "OPTIONS") if game_state == "options" else ("DUNGEON", "CRAWLER")
    for j, line in enumerate(heading):
        lettering(title_font, line, (190, 149 + j*46), ("#fff1c0", gold)[j])
    for i, label in enumerate(entries()):
        rect = button(i)
        active = enabled(i)
        focus = i == selected and active
        edge = gold if focus else ("#a98153" if active else "#494356")
        pygame.draw.rect(screen, "#563052" if focus else "#16142a", rect, border_radius=9)
        pygame.draw.rect(screen, edge, rect, 2, border_radius=9)
        if focus:
            for x in (rect.left+18, rect.right-18):
                y = rect.centery
                pygame.draw.polygon(screen, gold, [(x-5,y),(x,y-7),(x+5,y),(x,y+7)])
        lettering(button_font, label, rect.center, "#fff1c0" if active else "#90899d")
    hint = "Select to cycle settings" if game_state == "options" else "Space Quick   /   E Heavy   /   Shift Block"
    hud_text(screen, notice or hint, (190, 548), gold)


def draw_minimap(dungeon):
    seen = {p for p, room in dungeon.rooms.items() if room.visited}
    visible = seen | {step(p, d) for p in seen for d in dungeon.rooms[p].exits}
    left = min(x for x, y in visible)
    bottom = max(y for x, y in visible)
    def point(pos):
        return 27 + (pos[0]-left)*18, 571 + (pos[1]-bottom)*16
    for p in seen:
        for d in dungeon.rooms[p].exits:
            pygame.draw.line(screen, "#cfaf76", point(p), point(step(p, d)), 3)
    for p in visible:
        x, y = point(p)
        color = "#54485d" if p not in seen else "#c1b399"
        if p in seen and p == dungeon.exit_room:
            color = "#6be9ce"
        if p == dungeon.current:
            color = "#ffca51"
        pygame.draw.rect(screen, "#100d19", (x-8, y-6, 16, 13))
        pygame.draw.rect(screen, color, (x-6, y-4, 12, 9))


def draw_landmarks(dungeon):
    for dx, dy in dungeon.room.exits:
        axis = pygame.Vector2(dx, dy)
        side = axis.rotate(90)
        center = pygame.Vector2(400 + dx*360, 300 + dy*244)
        for offset in (0, 10):
            tip = center + axis*offset
            pygame.draw.lines(screen, gold, False,
                              [tip-axis*8-side*10, tip, tip-axis*8+side*10], 3)
    if dungeon.current == dungeon.key_room and not dungeon.has_key:
        draw_key(screen, KEY.center, pygame.time.get_ticks()/1000)
        hud_text(screen, "Golden key", (KEY.centerx, KEY.centery+39), gold)
    if dungeon.current == dungeon.exit_room:
        color = "#6be9ce" if dungeon.has_key else gold
        for pad, shade in [(0, "#161121"), (3, color), (6, "#382338")]:
            pygame.draw.rect(screen, shade, DOOR.inflate(-2*pad, -2*pad),
                             border_top_left_radius=32-pad, border_top_right_radius=32-pad)
        for x in range(380, 426, 10):
            screen.fill("#18142a", (x, 135, 4, 52))
        pygame.draw.circle(screen, color, (400, 154), 10)
        pygame.draw.circle(screen, "#201627", (400, 152), 4)
        screen.fill("#201627", (398, 152, 5, 10))
        hud_text(screen, "Exit" if dungeon.has_key else "Locked exit", (400, 208), color)


def draw_progress(hero):
    dungeon = hero.dungeon
    if dungeon:
        draw_landmarks(dungeon)
        if hero.x > 205 or hero.y < 395:
            draw_minimap(dungeon)
    if dungeon and dungeon.current == dungeon.chest_room:
        x, y = CHEST.topleft
        pygame.draw.rect(screen, "#462436", CHEST, border_radius=4)
        pygame.draw.rect(screen, gold, CHEST, 2, border_radius=4)
        screen.fill("#c59045", (x, y+10, 32, 3))
        if not hero.opened:
            pygame.draw.rect(screen, gold, (x+12, y+6, 8, 10), 2, border_radius=4)
            screen.fill("#ffcd68", (x+10, y+11, 12, 8))
        else:
            screen.fill("#140f1e", (x+3, y+3, 26, 10))
    for foe in hero.foes:
        foe.draw(screen)
    if hero.nova_ms > 4600:
        pygame.draw.circle(screen, "#9feaff", hero.get_rect().center, (5000-hero.nova_ms)//4, 3)
    if hero.y < 52 or any(e.rect.top < 52 for e in hero.foes):
        return
    pygame.draw.rect(screen, "#191326", (12, 10, 776, 38), border_radius=8)
    pygame.draw.rect(screen, gold, (12, 10, 776, 38), 1, border_radius=8)
    hud_text(screen, f"Lv {hero.level}     {hero.xp} / 90 XP", (100, 26), gold)
    screen.fill("#594065", (34, 39, 133, 3))
    screen.fill("#c293ff", (34, 39, int(133*hero.xp/90), 3))
    hint = "F   Enter dungeon 1"
    if dungeon:
        objective = "Find the exit" if dungeon.has_key else "Find the key"
        visited = sum(room.visited for room in dungeon.rooms.values())
        hint = f"Dungeon {hero.floor}   /   {visited} of {len(dungeon.rooms)} rooms   /   {objective}"
        if dungeon.current == dungeon.exit_room and hero.near(DOOR):
            hint = "F   Unlock and descend" if dungeon.has_key else "Locked   /   Find the key"
        elif dungeon.current == dungeon.chest_room and not hero.opened and hero.near(CHEST):
            hint = "F   Open chest"
    hud_text(screen, hero.message if hero.message_ms else hint, (390, 29), "#fff0ce")
    hud_text(screen, f"K   Skills  ({hero.points})", (700, 29), gold)
    if hero.ranks["Magic"] >= 2:
        label = f"{hero.nova_ms/1000:.1f}s" if hero.nova_ms else "Ready"
        hud_text(screen, f"Q   Nova   {label}", (698, 66), "#9feaff")


def skill_rect(col, row):
    return pygame.Rect(38+col*246, 192+row*108, 232, 82)


def draw_skills(hero):
    screen.blit(background, (0,0))
    pygame.draw.rect(screen, "#151124", (18, 30, 764, 540), border_radius=18)
    pygame.draw.rect(screen, gold, (18, 30, 764, 540), 2, border_radius=18)
    lettering(title_font, "Skill Tree", (400, 76), gold)
    hud_text(screen, f"Level {hero.level}     /     Available points  {hero.points}     /     One point per skill", (400, 122), "#fff1cd")
    for col, (branch, nodes) in enumerate(SKILLS.items()):
        color = ("#ffa582", "#99dfff", "#a4e299")[col]
        x = skill_rect(col, 0).centerx
        lettering(button_font, f"{col+1}   {branch}", (x, 161), color)
        pygame.draw.line(screen, color, (x, 200), (x, 465), 2)
        for row, (title, effect) in enumerate(nodes):
            rect = skill_rect(col, row)
            learned = row < hero.ranks[branch]
            ready = row == hero.ranks[branch] and hero.points > 0
            pygame.draw.rect(screen, "#32304a" if ready else "#201c31", rect, border_radius=9)
            pygame.draw.rect(screen, color if learned or ready else "#564964", rect, 2, border_radius=9)
            lettering(button_font, title, (x, rect.y+19), color)
            hud_text(screen, effect, (x, rect.y+43), "#fff1cd")
            status = "Learned" if learned else "Learn  + " if ready else "Locked"
            hud_text(screen, status, (x, rect.y+65), gold if ready else "#b8aaca")
    hud_text(screen, "Click an available skill or press 1 / 2 / 3 for a branch.     K or Esc to return", (400, 532), gold)


def handle_skills(event):
    if event.type == pygame.KEYDOWN:
        if event.key in (pygame.K_k, pygame.K_ESCAPE):
            change_state("playing")
        elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
            player.learn(list(SKILLS)[event.key - pygame.K_1])
    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        for i, branch in enumerate(SKILLS):
            if skill_rect(i, player.ranks[branch]).collidepoint(game_position(event.pos)):
                player.learn(branch)


def viewport():
    return screen.get_rect().fit(window.get_rect())


def game_position(pos):
    view = viewport()
    return ((pos[0] - view.x) * WIDTH / view.width,
            (pos[1] - view.y) * HEIGHT / view.height)


def handle_menu(event):
    global selected
    if event.type == pygame.KEYDOWN:
        if event.key in (pygame.K_UP, pygame.K_DOWN):
            step = 1 if event.key == pygame.K_DOWN else -1
            selected = (selected + step) % len(entries())
            while not enabled(selected):
                selected = (selected + step) % len(entries())
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            activate(selected)
    elif event.type == pygame.MOUSEMOTION or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
        x, y = game_position(event.pos)
        for i in range(len(entries())):
            if button(i).collidepoint(x, y) and enabled(i):
                selected = i
                if event.type == pygame.MOUSEBUTTONDOWN:
                    activate(i)
                break


MOVE_KEYS = {pygame.K_w: (0, -1), pygame.K_s: (0, 1),
             pygame.K_a: (-1, 0), pygame.K_d: (1, 0)}

while running:
    dt = min(clock.tick(FPS), 50)
    events = pygame.event.get()
    if game_state == "playing":
        keys = pygame.key.get_pressed()
        player.guard_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        elif game_state == "skills":
            handle_skills(event)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if game_state == "menu" and player:
                change_state("playing")
            elif game_state != "menu":
                change_state("menu")
        elif game_state in ("menu", "options"):
            handle_menu(event)
        elif game_state == "playing" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_k:
                change_state("skills")
            elif event.key == pygame.K_f:
                player.interact()
            elif event.key == pygame.K_q:
                player.cast()
            elif event.key in MOVE_KEYS:
                player.turn(pygame.Vector2(MOVE_KEYS[event.key]))
            elif event.key == pygame.K_SPACE:
                player.attack(QUICK)
            elif event.key == pygame.K_e:
                player.attack(HEAVY)
            elif event.key == pygame.K_i:
                player.heal()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if POTION_RECT.collidepoint(game_position(event.pos)):
                player.heal()

    if not running:
        break

    if game_state == "playing":
        player.move(player.walls)
        if player.dungeon:
            player.dungeon.cross(player)
        player.update_attack(dt, player.foes)
        player.update_floor(dt)
        player.update_guard(dt)
        arrival = player.floor == 1 and player.dungeon.current == START
        draw_room(screen, player.dungeon, pygame.time.get_ticks()/1000, player.walls, arrival)
        draw_progress(player)
        player.draw(screen)
        player.draw_bubbles(screen)
        player.bubbles_ms = max(0, player.bubbles_ms - dt)
        draw_hud(screen, player)
        occupied = [player.get_rect(), HUD_RECT] + [e.rect for e in player.foes]
        for enemy in player.foes:
            enemy.draw_overlay(screen, occupied)
    elif game_state == "skills":
        draw_skills(player)
    else:
        draw_menu()

    view = viewport()
    window.fill("black")
    scale = pygame.transform.smoothscale if smooth else pygame.transform.scale
    window.blit(screen if view.size == screen.get_size() else scale(screen, view.size), view)

    pygame.display.flip()

pygame.quit()
