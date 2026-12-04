from pathlib import Path
import importlib

try:
    pygame = importlib.import_module("pygame")
except ModuleNotFoundError as error:
    if error.name != "pygame":
        raise
    raise SystemExit("pygame is not installed. Install it with: python -m pip install pygame-ce") from error

pygame.init()

WIDTH = 800
HEIGHT = 600
FPS = 60
ASSETS = Path(__file__).resolve().parent / "assets"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dungeon Crawler")
font = pygame.font.Font(None, 24)
end_title_font = pygame.font.Font(None, 64)
clock = pygame.time.Clock()

running = True


class Player:
    def __init__(self):
        self.health = 100
        self.max_health = 100
        self.attack_damage = 15
        self.potions = 3
        self.attack_range = 50
        self.attack_cooldown = 500
        self.last_attack = -self.attack_cooldown
        self.attack_effect_duration = 150
        self.x = 400
        self.y = 300
        self.width = 32
        self.height = 32
        self.speed = 5
        self.colour = (50, 200, 100)
        self.image = pygame.image.load(str(ASSETS / "player.png")).convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.width, self.height))

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def draw_attack_effect(self, screen):
        elapsed = pygame.time.get_ticks() - self.last_attack
        if elapsed < self.attack_effect_duration:
            pygame.draw.circle(
                screen, (255, 215, 0), self.get_rect().center, self.attack_range, 2
            )

    def move(self, walls):
        keys = pygame.key.get_pressed()
        old_x = self.x
        if keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_d]:
            self.x += self.speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.x = old_x
                break

        old_y = self.y
        if keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_s]:
            self.y += self.speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.y = old_y
                break

        self.x = max(0, min(self.x, WIDTH - self.width))
        self.y = max(0, min(self.y, HEIGHT - self.height))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def heal(self):
        if self.health <= 0 or self.potions <= 0 or self.health >= self.max_health:
            return

        self.health = min(self.max_health, self.health + 30)
        self.potions -= 1

    def attack(self, enemies):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_attack < self.attack_cooldown:
            return

        player_rect = self.get_rect()
        player_position = pygame.Vector2(player_rect.center)
        target = None
        for enemy in enemies:
            if enemy.health <= 0:
                continue

            enemy_rect = enemy.get_rect()
            if player_rect.colliderect(enemy_rect):
                target = enemy
                break

            if target is None and player_position.distance_to(enemy_rect.center) <= self.attack_range:
                target = enemy

        if target is None:
            return

        target.health = max(0, target.health - self.attack_damage)
        self.last_attack = current_time
        if target.health == 0:
            enemies.remove(target)


class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 32
        self.height = 32
        self.health = 50
        self.max_health = 50
        self.speed = 2
        self.colour = (200, 50, 50)
        self.detection_radius = 200
        self.attack_damage = 8
        self.attack_range = 35
        self.attack_cooldown = 1000
        self.last_attack = -self.attack_cooldown
        self.image = pygame.image.load(str(ASSETS / "enemy.png")).convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.width, self.height))

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, player, walls):
        enemy_position = pygame.Vector2(self.x, self.y)
        player_position = pygame.Vector2(player.x, player.y)
        distance = enemy_position.distance_to(player_position)

        if distance > self.detection_radius:
            return

        old_x = self.x
        if player.x > self.x:
            self.x += self.speed
        elif player.x < self.x:
            self.x -= self.speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.x = old_x
                break

        old_y = self.y
        if player.y > self.y:
            self.y += self.speed
        elif player.y < self.y:
            self.y -= self.speed

        for wall in walls:
            if self.get_rect().colliderect(wall):
                self.y = old_y
                break

    def attack(self, player):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_attack < self.attack_cooldown:
            return

        enemy_position = pygame.Vector2(self.get_rect().center)
        player_position = pygame.Vector2(player.get_rect().center)
        distance = enemy_position.distance_to(player_position)

        if distance <= self.attack_range and player.health > 0:
            player.health = max(0, player.health - self.attack_damage)
            self.last_attack = current_time

    def draw_health_bar(self, screen):
        bar_width = 40
        bar_height = 5
        bar_x = self.x + (self.width - bar_width) // 2
        bar_y = self.y - 10
        health_percentage = self.health / self.max_health
        remaining_health_width = int(bar_width * health_percentage)

        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, remaining_health_width, bar_height))


player = Player()
enemies = [
    Enemy(600, 450),
    Enemy(100, 350),
    Enemy(350, 200)
]

walls = [
    pygame.Rect(150, 100, 500, 32),
    pygame.Rect(150, 100, 32, 200),
    pygame.Rect(618, 100, 32, 200),
    pygame.Rect(300, 400, 200, 32)
]

TILE_SIZE = 32
floor_texture = pygame.image.load(str(ASSETS / "floor.png")).convert()
wall_texture = pygame.image.load(str(ASSETS / "wall.png")).convert()
floor_texture = pygame.transform.scale(floor_texture, (TILE_SIZE, TILE_SIZE))
wall_texture = pygame.transform.scale(wall_texture, (TILE_SIZE, TILE_SIZE))


def draw_hud(screen, player, enemies):
    health_bar_width = 200
    health_bar_height = 20
    bar_x, bar_y = (20, 20)
    player_health_remaining_percentage = player.health / player.max_health
    player_health_remaining_width = int(health_bar_width * player_health_remaining_percentage)

    pygame.draw.rect(screen, (0, 0, 0), (bar_x, bar_y, health_bar_width, health_bar_height))
    pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, player_health_remaining_width, health_bar_height))

    health_text = font.render(f"Health: {player.health}/{player.max_health}", True, (255, 255, 255))
    screen.blit(health_text, (20, 45))
    potion_text = font.render(f"Potions: {player.potions}", True, (255, 255, 255))
    screen.blit(potion_text, (20, 65))
    enemy_text = font.render(f"Enemies remaining: {len(enemies)}", True, (255, 255, 255))
    screen.blit(enemy_text, (20, 85))


def draw_floor(screen):
    for x in range(0, WIDTH, TILE_SIZE):
        for y in range(0, HEIGHT, TILE_SIZE):
            screen.blit(floor_texture, (x, y))


def draw_walls(screen, walls):
    for wall in walls:
        screen.set_clip(wall)
        for x in range(wall.left, wall.right, TILE_SIZE):
            for y in range(wall.top, wall.bottom, TILE_SIZE):
                screen.blit(wall_texture, (x, y))
        screen.set_clip(None)


def draw_end_screen(screen, game_state):
    center_x, center_y = screen.get_rect().center
    if game_state == "victory":
        title = end_title_font.render("VICTORY", True, (255, 215, 0))
        subtitle = font.render("All enemies defeated!", True, (255, 255, 255))
        screen.blit(title, title.get_rect(midbottom=(center_x, center_y)))
        screen.blit(subtitle, subtitle.get_rect(midtop=(center_x, center_y + 8)))
    elif game_state == "game_over":
        title = end_title_font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(center_x, center_y)))


game_state = "playing"

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif game_state == "playing" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.attack(enemies)
            elif event.key == pygame.K_i:
                player.heal()

    if not running:
        break

    if game_state == "playing":
        player.move(walls)
        for enemy in enemies:
            enemy.move(player, walls)
            enemy.attack(player)

        if player.health <= 0:
            game_state = "game_over"
        elif not enemies:
            game_state = "victory"

    screen.fill((25, 25, 35))
    if game_state == "playing":
        draw_floor(screen)
        draw_walls(screen, walls)
        player.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
            enemy.draw_health_bar(screen)
        player.draw_attack_effect(screen)
        draw_hud(screen, player, enemies)
    else:
        draw_end_screen(screen, game_state)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
