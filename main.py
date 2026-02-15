import pygame
import random
import json
import os

pygame.init()

WIDTH, HEIGHT = 480, 320
FPS = 60
TILE = 32

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zephora Legends")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 16)

# =========================
# TYPE SYSTEM
# =========================

TYPE_CHART = {
    "Fire": {"Grass": 2, "Water": 0.5},
    "Water": {"Fire": 2, "Grass": 0.5},
    "Grass": {"Water": 2, "Fire": 0.5},
    "Electric": {"Water": 2},
    "Dark": {"Psychic": 2},
    "Psychic": {"Dark": 0.5},
}

# =========================
# MOVE CLASS
# =========================

class Move:
    def __init__(self, name, power, mtype):
        self.name = name
        self.power = power
        self.type = mtype

# =========================
# CREATURE CLASS
# =========================

class Creature:
    def __init__(self, name, ctype, level):
        self.name = name
        self.type = ctype
        self.level = level
        self.max_hp = 20 + level * 5
        self.hp = self.max_hp
        self.attack = 5 + level * 2
        self.defense = 4 + level * 2
        self.exp = 0
        self.moves = [
            Move("Strike", 8, "Normal"),
            Move(f"{ctype} Blast", 12, ctype)
        ]

    def is_fainted(self):
        return self.hp <= 0

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= 20:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp = 0
        self.max_hp += 5
        self.attack += 2
        self.defense += 2
        self.hp = self.max_hp

    def attack_target(self, target, move):
        base = move.power + self.attack - target.defense
        modifier = TYPE_CHART.get(move.type, {}).get(target.type, 1)
        damage = max(1, int(base * modifier))
        target.hp -= damage
        return damage, modifier

# =========================
# PLAYER
# =========================

class Player:
    def __init__(self):
        self.x = 200
        self.y = 150
        self.speed = 4
        self.team = [Creature("Flamora", "Fire", 5)]
        self.badges = 0

player = Player()

# =========================
# MAP
# =========================

MAP = [
"GGGGGGGGGGGGGGG",
"G.............G",
"G.....G.......G",
"G.............G",
"G.............G",
"GGGGGGGGGGGGGGG"
]

def draw_map():
    for y, row in enumerate(MAP):
        for x, tile in enumerate(row):
            color = (34,177,76) if tile == "G" else (150,150,150)
            pygame.draw.rect(screen, color, (x*TILE, y*TILE, TILE, TILE))

# =========================
# BATTLE SYSTEM
# =========================

class Battle:
    def __init__(self, enemy):
        self.enemy = enemy
        self.active = True
        self.turn = "player"
        self.message = "Battle Start!"

    def update(self):
        if self.turn == "enemy":
            move = random.choice(self.enemy.moves)
            damage, _ = self.enemy.attack_target(player.team[0], move)
            self.message = f"{self.enemy.name} used {move.name}!"
            self.turn = "player"

    def player_attack(self):
        move = player.team[0].moves[1]
        damage, modifier = player.team[0].attack_target(self.enemy, move)
        self.message = f"You used {move.name}!"
        self.turn = "enemy"

        if self.enemy.is_fainted():
            self.message = "Enemy defeated!"
            player.team[0].gain_exp(15)
            player.badges += 1
            self.active = False

    def draw(self):
        screen.fill((200,200,255))
        text1 = font.render(f"{player.team[0].name} HP:{player.team[0].hp}", True, (0,0,0))
        text2 = font.render(f"{self.enemy.name} HP:{self.enemy.hp}", True, (0,0,0))
        text3 = font.render(self.message, True, (0,0,0))
        screen.blit(text1, (20, 20))
        screen.blit(text2, (20, 50))
        screen.blit(text3, (20, 90))

# =========================
# SAVE SYSTEM
# =========================

def save_game():
    data = {
        "level": player.team[0].level,
        "badges": player.badges
    }
    with open("save.json", "w") as f:
        json.dump(data, f)

def load_game():
    if os.path.exists("save.json"):
        with open("save.json", "r") as f:
            data = json.load(f)
            player.team[0].level = data["level"]
            player.badges = data["badges"]

# =========================
# GAME LOOP
# =========================

battle = None
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if battle and event.key == pygame.K_SPACE:
                battle.player_attack()
            if event.key == pygame.K_s:
                save_game()
            if event.key == pygame.K_l:
                load_game()

    keys = pygame.key.get_pressed()

    if not battle:
        if keys[pygame.K_LEFT]: player.x -= player.speed
        if keys[pygame.K_RIGHT]: player.x += player.speed
        if keys[pygame.K_UP]: player.y -= player.speed
        if keys[pygame.K_DOWN]: player.y += player.speed
        if keys[pygame.K_b]:
            enemy = Creature("Aquarion", "Water", 5)
            battle = Battle(enemy)

    screen.fill((0,0,0))

    if battle:
        if battle.active:
            battle.update()
            battle.draw()
        else:
            battle = None
    else:
        draw_map()
        pygame.draw.rect(screen, (0,0,255), (player.x, player.y, 20, 20))

    pygame.display.flip()

pygame.quit()
