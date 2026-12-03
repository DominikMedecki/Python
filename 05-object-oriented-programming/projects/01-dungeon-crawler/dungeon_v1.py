import random


class Player:
    def __init__(self, name):
        self.name = name
        self.health = 100
        self.max_health = 100
        self.attack_damage = 15
        self.potions = 3
        self.enemies_defeated = 0

    def take_damage(self, damage):
        self.health = max(0, self.health - damage)

    def attack(self, enemy):
        enemy.take_damage(self.attack_damage)
        print(f"{self.name} attacks {enemy.name} for {self.attack_damage} damage")

    def heal(self, amount):
        if self.potions <= 0:
            print("You have no potions left")
            return
        if self.health == self.max_health:
            print("You are already at full health")
            return
        self.potions -= 1
        self.health = min(self.max_health, self.health + amount)
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Potions left: {self.potions}")

    def is_alive(self):
        return self.health > 0


class Enemy:
    def __init__(self, name, health, attack_damage):
        self.name = name
        self.health = health
        self.attack_damage = attack_damage

    def take_damage(self, damage):
        self.health = max(0, self.health - damage)

    def is_alive(self):
        return self.health > 0


def generate_enemy():
    enemy_types = [
        ("Goblin", 30, 8),
        ("Skeleton", 45, 10),
        ("Orc", 60, 12),
        ("Troll", 80, 18)
    ]
    name, health, attack_damage = random.choice(enemy_types)
    return Enemy(name, health, attack_damage)


def combat(player, enemy):
    while player.is_alive() and enemy.is_alive():
        print("========== COMBAT ==========")
        print(f"Health: {player.health}/{player.max_health}")
        print(f"Enemy: {enemy.name} | Health: {enemy.health}")
        print(f"Potions: {player.potions}")
        print("1. Attack")
        print("2. Use Potion")
        player_selection = input("Choose an action: ").strip()

        if player_selection == "1":
            player.attack(enemy)
        elif player_selection == "2":
            if player.potions <= 0 or player.health == player.max_health:
                print("Cannot use a potion.")
                continue
            player.heal(30)
        else:
            print("Invalid action. Please try again.")
            continue

        if enemy.is_alive():
            player.take_damage(enemy.attack_damage)
            print(f"{enemy.name} attacks {player.name} for {enemy.attack_damage} damage")

    if player.is_alive():
        player.enemies_defeated += 1
        print(f"You defeated {enemy.name}!")
    else:
        print("Game over!")


def explore_dungeon(player):
    for room in range(1, 6):
        print(f"Exploring room {room}...")
        if random.random() < 0.7:
            enemy = generate_enemy()
            print(f"A wild {enemy.name} appears!")
            combat(player, enemy)
            if not player.is_alive():
                break
        else:
            print("This room is empty.")

    if player.is_alive():
        print("Congratulations! You completed the dungeon!")
    else:
        print("Your adventure has ended.")


def display_game_summary(player):
    result = "Victory" if player.is_alive() else "Defeat"
    print("========== DUNGEON SUMMARY ==========")
    print(f"Player Name: {player.name}")
    print(f"Health: {player.health}/{player.max_health}")
    print(f"Potions remaining: {player.potions}")
    print(f"Enemies defeated: {player.enemies_defeated}")
    print(f"Result: {result}")
    print("=====================================")


def main():
    print("====================================")
    print("          DUNGEON CRAWLER")
    print("====================================")
    player_name = input("Enter your character's name: ").strip()
    player = Player(player_name)
    print(f"Welcome, {player.name}! Your adventure begins now.")
    print(f"Health: {player.health}/{player.max_health}")
    print(f"Attack Damage: {player.attack_damage}")
    print(f"Potions: {player.potions}")
    explore_dungeon(player)
    display_game_summary(player)


if __name__ == "__main__":
    main()
