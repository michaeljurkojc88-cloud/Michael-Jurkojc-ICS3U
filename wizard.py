import math
import pygame

pygame.init()

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Knight Parkour - Campaign & Final Boss")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 24)
big_font = pygame.font.SysFont(None, 60)

# Colors
SKY_TOP = (24, 36, 66)
SKY_BOTTOM = (72, 106, 162)
HILL_FAR = (40, 62, 100)
HILL_NEAR = (30, 48, 78)

PLATFORM_TOP = (92, 184, 92)
PLATFORM_BODY = (92, 64, 42)
PLATFORM_BORDER = (52, 36, 22)
STONE_TOP = (150, 160, 178)
STONE_BODY = (76, 82, 98)
GOAL_GOLD = (255, 210, 50)

ARMOR_LIGHT = (195, 205, 220)
ARMOR_DARK = (115, 128, 148)
PLUME_RED = (225, 65, 65)
BLADE_SILVER = (235, 245, 255)
SLASH_GLOW = (150, 235, 255)
HILT_GOLD = (240, 190, 45)

ENEMY_BODY = (175, 55, 75)
ENEMY_DARK = (105, 25, 40)
ENEMY_EYE = (255, 235, 90)
BOSS_BODY = (98, 34, 132)
BOSS_ARMOR = (52, 20, 74)
BOSS_GLOW = (255, 90, 160)
PROJ_COLOR = (255, 120, 70)
SPARK_COLOR = (255, 220, 90)

LOCKED_GRAY = (85, 92, 108)
UNLOCKED_BLUE = (65, 135, 225)
COMPLETED_GREEN = (68, 178, 98)

WHITE = (255, 255, 255)
BLACK = (14, 17, 24)

# Physics & combat constants
GRAVITY = 0.65
MAX_FALL_SPEED = 16.0
MOVE_SPEED = 5.8
JUMP_SPEED = -14.6
COYOTE_FRAMES = 6
JUMP_BUFFER_FRAMES = 6

ATTACK_DURATION = 10
ATTACK_COOLDOWN = 18
INVULN_FRAMES = 45

LEVEL_DEFS = [
    {
        "id": 1,
        "name": "1. Sunlit Outskirts",
        "subtitle": "Warm-up jumps and patrols",
        "map_pos": (220, 430),
        "theme": "grass",
        "spawn": (90, 500),
        "platforms": [
            pygame.Rect(0, 560, 450, 140),
            pygame.Rect(540, 520, 220, 180),
            pygame.Rect(850, 460, 220, 240),
            pygame.Rect(1160, 410, 200, 290),
            pygame.Rect(1450, 480, 260, 220),
            pygame.Rect(1800, 420, 190, 280),
            pygame.Rect(2080, 360, 210, 340),
            pygame.Rect(2380, 430, 250, 270),
            pygame.Rect(2720, 360, 210, 340),
            pygame.Rect(3020, 300, 380, 400),
        ],
        "enemies": [
            (630, 482, 550, 750, 2.0),
            (1230, 372, 1170, 1350, 2.2),
            (1550, 442, 1460, 1700, 2.4),
            (2480, 392, 2390, 2620, 2.5),
            (3150, 262, 3040, 3320, 2.3),
        ],
        "goal": pygame.Rect(3325, 220, 48, 80),
        "boss": None,
    },
    {
        "id": 2,
        "name": "2. Skybridge Gaps",
        "subtitle": "Long leaps and faster guards",
        "map_pos": (680, 320),
        "theme": "grass",
        "spawn": (90, 500),
        "platforms": [
            pygame.Rect(0, 560, 380, 140),
            pygame.Rect(490, 500, 180, 200),
            pygame.Rect(790, 430, 170, 270),
            pygame.Rect(1080, 360, 160, 340),
            pygame.Rect(1360, 440, 220, 260),
            pygame.Rect(1700, 370, 165, 330),
            pygame.Rect(1990, 290, 165, 410),
            pygame.Rect(2280, 360, 210, 340),
            pygame.Rect(2610, 290, 175, 410),
            pygame.Rect(2910, 230, 175, 470),
            pygame.Rect(3210, 310, 230, 390),
            pygame.Rect(3560, 250, 420, 450),
        ],
        "enemies": [
            (560, 462, 500, 660, 2.5),
            (860, 392, 800, 950, 2.7),
            (1450, 402, 1370, 1570, 2.8),
            (1770, 332, 1710, 1855, 2.9),
            (2360, 322, 2290, 2480, 3.0),
            (2970, 192, 2920, 3075, 3.1),
            (3700, 212, 3580, 3890, 3.0),
        ],
        "goal": pygame.Rect(3905, 170, 48, 80),
        "boss": None,
    },
    {
        "id": 3,
        "name": "3. Ruined Bastion",
        "subtitle": "Steep climbs and dense ambushes",
        "map_pos": (1160, 450),
        "theme": "stone",
        "spawn": (90, 500),
        "platforms": [
            pygame.Rect(0, 560, 400, 140),
            pygame.Rect(500, 490, 190, 210),
            pygame.Rect(790, 410, 180, 290),
            pygame.Rect(1080, 330, 170, 370),
            pygame.Rect(1360, 260, 170, 440),
            pygame.Rect(1650, 350, 240, 350),
            pygame.Rect(2010, 280, 180, 420),
            pygame.Rect(2310, 210, 175, 490),
            pygame.Rect(2610, 300, 240, 400),
            pygame.Rect(2970, 230, 185, 470),
            pygame.Rect(3280, 170, 185, 530),
            pygame.Rect(3590, 250, 240, 450),
            pygame.Rect(3950, 190, 450, 510),
        ],
        "enemies": [
            (580, 452, 510, 680, 2.8),
            (860, 372, 800, 960, 3.0),
            (1430, 222, 1370, 1520, 3.1),
            (1750, 312, 1660, 1880, 3.3),
            (2090, 242, 2020, 2180, 3.2),
            (2710, 262, 2620, 2840, 3.4),
            (3350, 132, 3290, 3455, 3.4),
            (4120, 152, 3970, 4310, 3.3),
        ],
        "goal": pygame.Rect(4325, 110, 48, 80),
        "boss": None,
    },
    {
        "id": 4,
        "name": "4. Obsidian Citadel",
        "subtitle": "Ascend the ramparts and defeat the Final Boss",
        "map_pos": (1640, 290),
        "theme": "stone",
        "spawn": (90, 500),
        "platforms": [
            pygame.Rect(0, 560, 360, 140),
            pygame.Rect(460, 490, 180, 210),
            pygame.Rect(740, 410, 180, 290),
            pygame.Rect(1020, 340, 190, 360),
            pygame.Rect(1320, 420, 220, 280),
            pygame.Rect(1650, 350, 190, 350),
            pygame.Rect(1950, 280, 190, 420),
            # Boss Arena floor & upper flanking ledges
            pygame.Rect(2250, 540, 920, 160),
            pygame.Rect(2360, 410, 180, 24),
            pygame.Rect(2880, 410, 180, 24),
        ],
        "enemies": [
            (540, 452, 470, 630, 3.0),
            (1100, 302, 1030, 1200, 3.2),
            (1730, 312, 1660, 1830, 3.4),
        ],
        "goal": None,
        "boss": {
            "arena_left": 2250,
            "arena_right": 3170,
            "floor_y": 540,
            "x": 2920,
            "y": 420,
            "w": 84,
            "h": 120,
            "max_hp": 14,
        },
    },
]

MAP_WORLD_WIDTH = 2050


def build_knight_sprites(w=44, h=56):
    """Creates left- and right-facing knight surfaces."""
    sprites = {}
    for facing in ("right", "left"):
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        pygame.draw.rect(surf, ARMOR_DARK, (10, 38, 9, 15), border_radius=2)
        pygame.draw.rect(surf, ARMOR_DARK, (25, 38, 9, 15), border_radius=2)

        pygame.draw.rect(surf, ARMOR_LIGHT, (9, 20, 26, 21), border_radius=4)
        pygame.draw.rect(surf, ARMOR_DARK, (9, 20, 26, 21), 2, border_radius=4)

        pygame.draw.circle(surf, ARMOR_LIGHT, (22, 13), 11)
        pygame.draw.circle(surf, ARMOR_DARK, (22, 13), 11, 2)

        if facing == "right":
            pygame.draw.rect(surf, BLACK, (21, 11, 9, 4))
            pygame.draw.polygon(surf, PLUME_RED, [(15, 4), (4, 0), (11, 10)])
        else:
            pygame.draw.rect(surf, BLACK, (14, 11, 9, 4))
            pygame.draw.polygon(surf, PLUME_RED, [(29, 4), (40, 0), (33, 10)])

        sprites[facing] = surf
    return sprites


def get_sword_hitbox(player_rect, facing):
    """Returns the world-space rectangle of the knight's sword slash."""
    reach = 50
    height = 36
    y = player_rect.centery - height // 2
    if facing == "right":
        return pygame.Rect(player_rect.right - 4, y, reach, height)
    return pygame.Rect(player_rect.left - reach + 4, y, reach, height)


def build_level_entities(level_def):
    """Instantiates mutable platforms, enemies, goal, and optional boss for a level."""
    platforms = [pygame.Rect(r.x, r.y, r.width, r.height) for r in level_def["platforms"]]
    enemies = [
        {
            "rect": pygame.Rect(ex, ey, 38, 38),
            "min_x": mn,
            "max_x": mx,
            "speed": spd,
            "dir": 1,
            "alive": True,
        }
        for (ex, ey, mn, mx, spd) in level_def["enemies"]
    ]
    goal = pygame.Rect(level_def["goal"].x, level_def["goal"].y, level_def["goal"].width, level_def["goal"].height) if level_def["goal"] else None

    boss = None
    if level_def["boss"]:
        b = level_def["boss"]
        boss = {
            "rect": pygame.Rect(b["x"], b["y"], b["w"], b["h"]),
            "hp": b["max_hp"],
            "max_hp": b["max_hp"],
            "vel_x": 0.0,
            "vel_y": 0.0,
            "facing": "left",
            "arena_left": b["arena_left"],
            "arena_right": b["arena_right"],
            "floor_y": b["floor_y"],
            "action_timer": 75,
            "state": "patrol",  # patrol, windup_lunge, lunge, shoot
            "hurt_timer": 0,
            "alive": True,
        }

    return platforms, enemies, goal, boss


def draw_background(cam_x, theme):
    """Draws sky gradient and parallax hills/pillars."""
    for y in range(SCREEN_HEIGHT):
        t = y / SCREEN_HEIGHT
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * t)
        pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

    far_offset = -(cam_x * 0.2) % 400
    for x in range(int(far_offset) - 400, SCREEN_WIDTH + 400, 400):
        pygame.draw.circle(screen, HILL_FAR, (x + 120, 520), 170)
        pygame.draw.circle(screen, HILL_FAR, (x + 310, 540), 140)
    pygame.draw.rect(screen, HILL_FAR, (0, 520, SCREEN_WIDTH, 180))

    near_offset = -(cam_x * 0.45) % 500
    for x in range(int(near_offset) - 500, SCREEN_WIDTH + 500, 500):
        if theme == "stone":
            pygame.draw.rect(screen, HILL_NEAR, (x + 80, 260, 44, 340))
            pygame.draw.rect(screen, HILL_NEAR, (x + 320, 310, 36, 290))
        else:
            pygame.draw.circle(screen, HILL_NEAR, (x + 160, 590), 150)
            pygame.draw.circle(screen, HILL_NEAR, (x + 390, 600), 120)
    pygame.draw.rect(screen, HILL_NEAR, (0, 590, SCREEN_WIDTH, 110))


def spawn_sparks(sparks, x, y, count=12, color=SPARK_COLOR):
    for i in range(count):
        angle = (2 * math.pi * i) / count
        sparks.append(
            {
                "x": float(x),
                "y": float(y),
                "vx": math.cos(angle) * 4.5,
                "vy": math.sin(angle) * 4.5 - 1.5,
                "life": 22,
                "color": color,
            }
        )


def start_level(level_idx):
    """Initializes player and world state for LEVEL_DEFS[level_idx]."""
    ldef = LEVEL_DEFS[level_idx]
    sx, sy = ldef["spawn"]
    player = pygame.Rect(sx, sy, 44, 56)
    platforms, enemies, goal, boss = build_level_entities(ldef)
    return {
        "level_idx": level_idx,
        "player": player,
        "vel_x": 0.0,
        "vel_y": 0.0,
        "facing": "right",
        "on_ground": False,
        "coyote_timer": 0,
        "jump_buffer": 0,
        "attack_timer": 0,
        "attack_cooldown": 0,
        "invuln_timer": 0,
        "hp": 5,
        "max_hp": 5,
        "score": 0,
        "platforms": platforms,
        "enemies": enemies,
        "goal": goal,
        "boss": boss,
        "projectiles": [],
        "sparks": [],
        "cam_x": max(0.0, player.centerx - SCREEN_WIDTH * 0.35),
        "status": "playing",  # playing, level_clear, gameover
    }


def draw_level_map(map_scroll, unlocked_idx, completed_set, unlock_all_override, selected_idx):
    """Renders the scrollable overworld map for selecting levels."""
    for y in range(SCREEN_HEIGHT):
        t = y / SCREEN_HEIGHT
        r = int(22 + 28 * t)
        g = int(34 + 52 * t)
        b = int(58 + 76 * t)
        pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

    # Scrolling ground band & route line
    ground_y = 540
    pygame.draw.rect(screen, (42, 74, 54), (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))

    pts = [(lx - map_scroll, ly) for (lx, ly) in [d["map_pos"] for d in LEVEL_DEFS]]
    if len(pts) >= 2:
        pygame.draw.lines(screen, (215, 195, 145), False, pts, 6)

    node_rects = []
    for idx, ldef in enumerate(LEVEL_DEFS):
        nx = ldef["map_pos"][0] - map_scroll
        ny = ldef["map_pos"][1]
        is_unlocked = unlock_all_override or (idx <= unlocked_idx)
        is_completed = idx in completed_set
        is_selected = idx == selected_idx

        if is_completed:
            fill = COMPLETED_GREEN
        elif is_unlocked:
            fill = UNLOCKED_BLUE
        else:
            fill = LOCKED_GRAY

        radius = 36
        if is_selected:
            pygame.draw.circle(screen, GOAL_GOLD, (int(nx), int(ny)), radius + 6, 4)

        pygame.draw.circle(screen, fill, (int(nx), int(ny)), radius)
        pygame.draw.circle(screen, WHITE, (int(nx), int(ny)), radius, 3)

        num_surf = font.render(str(ldef["id"]), True, WHITE)
        screen.blit(num_surf, num_surf.get_rect(center=(int(nx), int(ny))))

        # Label card below node
        label_color = WHITE if is_unlocked else (175, 180, 192)
        title_surf = small_font.render(ldef["name"], True, label_color)
        status_label = "CLEARED" if is_completed else ("UNLOCKED" if is_unlocked else "LOCKED")
        status_surf = small_font.render(status_label, True, GOAL_GOLD if is_selected else label_color)

        screen.blit(title_surf, title_surf.get_rect(center=(int(nx), int(ny) + 54)))
        screen.blit(status_surf, status_surf.get_rect(center=(int(nx), int(ny) + 74)))

        node_rects.append((idx, pygame.Rect(int(nx) - radius, int(ny) - radius, radius * 2, radius * 2), is_unlocked))

    header = big_font.render("Level Select Map", True, WHITE)
    hint = small_font.render(
        "A/D or Left/Right or Scroll: Pan Map  |  Click or Enter/Space: Play  |  U: Toggle Unlock All",
        True,
        (215, 225, 240),
    )
    screen.blit(header, (28, 22))
    screen.blit(hint, (28, 86))

    if unlock_all_override:
        badge = small_font.render("[Unlock All: ON]", True, GOAL_GOLD)
        screen.blit(badge, (SCREEN_WIDTH - 170, 32))

    return node_rects


knight_sprites = build_knight_sprites()
mode = "map"  # "map" or "game"
unlocked_level_idx = 0
completed_levels = set()
unlock_all = False
selected_map_idx = 0
map_scroll = 0.0
game = None

running = True
while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif mode == "map":
            if event.type == pygame.MOUSEWHEEL:
                map_scroll -= event.y * 70
                map_scroll = max(0.0, min(map_scroll, float(MAP_WORLD_WIDTH - SCREEN_WIDTH)))
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_u:
                    unlock_all = not unlock_all
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    selected_map_idx = min(len(LEVEL_DEFS) - 1, selected_map_idx + 1)
                    target_scroll = LEVEL_DEFS[selected_map_idx]["map_pos"][0] - SCREEN_WIDTH * 0.5
                    map_scroll = max(0.0, min(target_scroll, float(MAP_WORLD_WIDTH - SCREEN_WIDTH)))
                elif event.key in (pygame.K_a, pygame.K_LEFT):
                    selected_map_idx = max(0, selected_map_idx - 1)
                    target_scroll = LEVEL_DEFS[selected_map_idx]["map_pos"][0] - SCREEN_WIDTH * 0.5
                    map_scroll = max(0.0, min(target_scroll, float(MAP_WORLD_WIDTH - SCREEN_WIDTH)))
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if unlock_all or selected_map_idx <= unlocked_level_idx:
                        game = start_level(selected_map_idx)
                        mode = "game"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for idx, d in enumerate(LEVEL_DEFS):
                    nx = d["map_pos"][0] - map_scroll
                    ny = d["map_pos"][1]
                    if math.hypot(mx - nx, my - ny) <= 38:
                        selected_map_idx = idx
                        if unlock_all or idx <= unlocked_level_idx:
                            game = start_level(idx)
                            mode = "game"
                        break

        elif mode == "game" and game is not None:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_m):
                    mode = "map"
                elif event.key in (pygame.K_w, pygame.K_UP, pygame.K_SPACE) and game["status"] == "playing":
                    game["jump_buffer"] = JUMP_BUFFER_FRAMES
                elif event.key in (pygame.K_j, pygame.K_z) and game["status"] == "playing":
                    if game["attack_cooldown"] == 0:
                        game["attack_timer"] = ATTACK_DURATION
                        game["attack_cooldown"] = ATTACK_COOLDOWN
                elif event.key == pygame.K_r:
                    game = start_level(game["level_idx"])
                elif event.key == pygame.K_RETURN and game["status"] == "level_clear":
                    next_idx = game["level_idx"] + 1
                    if next_idx < len(LEVEL_DEFS):
                        selected_map_idx = next_idx
                        game = start_level(next_idx)
                    else:
                        mode = "map"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game["status"] == "playing":
                if game["attack_cooldown"] == 0:
                    game["attack_timer"] = ATTACK_DURATION
                    game["attack_cooldown"] = ATTACK_COOLDOWN

    if mode == "map":
        keys = pygame.key.get_pressed()
        pan_dir = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        if pan_dir != 0:
            map_scroll += pan_dir * 8.0
            map_scroll = max(0.0, min(map_scroll, float(MAP_WORLD_WIDTH - SCREEN_WIDTH)))

        draw_level_map(map_scroll, unlocked_level_idx, completed_levels, unlock_all, selected_map_idx)

    elif mode == "game" and game is not None:
        ldef = LEVEL_DEFS[game["level_idx"]]
        player = game["player"]
        platforms = game["platforms"]
        enemies = game["enemies"]
        boss = game["boss"]
        projectiles = game["projectiles"]
        sparks = game["sparks"]

        if game["status"] == "playing":
            keys = pygame.key.get_pressed()
            move_dir = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            game["vel_x"] = move_dir * MOVE_SPEED
            if move_dir > 0:
                game["facing"] = "right"
            elif move_dir < 0:
                game["facing"] = "left"

            if game["on_ground"]:
                game["coyote_timer"] = COYOTE_FRAMES
            elif game["coyote_timer"] > 0:
                game["coyote_timer"] -= 1

            if game["jump_buffer"] > 0:
                game["jump_buffer"] -= 1

            if game["jump_buffer"] > 0 and game["coyote_timer"] > 0:
                game["vel_y"] = JUMP_SPEED
                game["on_ground"] = False
                game["coyote_timer"] = 0
                game["jump_buffer"] = 0

            if game["attack_timer"] > 0:
                game["attack_timer"] -= 1
            if game["attack_cooldown"] > 0:
                game["attack_cooldown"] -= 1
            if game["invuln_timer"] > 0:
                game["invuln_timer"] -= 1

            game["vel_y"] = min(game["vel_y"] + GRAVITY, MAX_FALL_SPEED)

            # Horizontal movement & platform collisions
            player.x += int(round(game["vel_x"]))
            if player.left < 0:
                player.left = 0
            for plat in platforms:
                if player.colliderect(plat):
                    if game["vel_x"] > 0:
                        player.right = plat.left
                    elif game["vel_x"] < 0:
                        player.left = plat.right

            # Vertical movement & platform collisions
            game["on_ground"] = False
            player.y += int(round(game["vel_y"]))
            for plat in platforms:
                if player.colliderect(plat):
                    if game["vel_y"] > 0:
                        player.bottom = plat.top
                        game["vel_y"] = 0.0
                        game["on_ground"] = True
                    elif game["vel_y"] < 0:
                        player.top = plat.bottom
                        game["vel_y"] = 0.0

            def damage_player():
                if game["invuln_timer"] == 0:
                    game["hp"] -= 1
                    game["invuln_timer"] = INVULN_FRAMES
                    spawn_sparks(sparks, player.centerx, player.centery, 8, PLUME_RED)
                    if game["hp"] <= 0:
                        game["status"] = "gameover"

            # Sword hits against enemies and boss
            if game["attack_timer"] > 0:
                sword_box = get_sword_hitbox(player, game["facing"])
                for enemy in enemies:
                    if enemy["alive"] and sword_box.colliderect(enemy["rect"]):
                        enemy["alive"] = False
                        game["score"] += 100
                        spawn_sparks(sparks, enemy["rect"].centerx, enemy["rect"].centery, 12, SPARK_COLOR)

                if boss and boss["alive"] and boss["hurt_timer"] == 0 and sword_box.colliderect(boss["rect"]):
                    boss["hp"] -= 1
                    boss["hurt_timer"] = 14
                    game["score"] += 150
                    knock = -10 if game["facing"] == "right" else 10
                    boss["rect"].x = max(
                        boss["arena_left"],
                        min(boss["arena_right"] - boss["rect"].width, boss["rect"].x + knock),
                    )
                    spawn_sparks(sparks, boss["rect"].centerx, boss["rect"].centery, 14, BOSS_GLOW)
                    if boss["hp"] <= 0:
                        boss["alive"] = False
                        game["score"] += 1000
                        spawn_sparks(sparks, boss["rect"].centerx, boss["rect"].centery, 28, GOAL_GOLD)
                        completed_levels.add(game["level_idx"])
                        unlocked_level_idx = max(unlocked_level_idx, min(len(LEVEL_DEFS) - 1, game["level_idx"] + 1))
                        game["status"] = "level_clear"

            # Update patrol enemies
            for enemy in enemies:
                if not enemy["alive"]:
                    continue
                er = enemy["rect"]
                er.x += int(enemy["speed"] * enemy["dir"])
                if er.left <= enemy["min_x"]:
                    er.left = enemy["min_x"]
                    enemy["dir"] = 1
                elif er.right >= enemy["max_x"]:
                    er.right = enemy["max_x"]
                    enemy["dir"] = -1

                if er.colliderect(player):
                    damage_player()

            # Update Final Boss AI
            if boss and boss["alive"]:
                if boss["hurt_timer"] > 0:
                    boss["hurt_timer"] -= 1

                enraged = boss["hp"] <= boss["max_hp"] // 2
                boss["action_timer"] -= 1

                if boss["state"] == "patrol":
                    patrol_spd = 3.6 if enraged else 2.3
                    boss["facing"] = "left" if player.centerx < boss["rect"].centerx else "right"
                    boss["rect"].x += int(patrol_spd * (1 if boss["facing"] == "right" else -1))
                    boss["rect"].x = max(boss["arena_left"], min(boss["arena_right"] - boss["rect"].width, boss["rect"].x))

                    if boss["action_timer"] <= 0:
                        if abs(player.centerx - boss["rect"].centerx) < 280 and abs(player.centery - boss["rect"].centery) < 120:
                            boss["state"] = "windup_lunge"
                            boss["action_timer"] = 24
                        else:
                            boss["state"] = "shoot"
                            boss["action_timer"] = 18

                elif boss["state"] == "windup_lunge":
                    boss["facing"] = "left" if player.centerx < boss["rect"].centerx else "right"
                    if boss["action_timer"] <= 0:
                        boss["state"] = "lunge"
                        boss["vel_x"] = (10.5 if enraged else 8.0) * (1 if boss["facing"] == "right" else -1)
                        boss["vel_y"] = -7.5
                        boss["action_timer"] = 24

                elif boss["state"] == "lunge":
                    boss["vel_y"] += GRAVITY * 0.85
                    boss["rect"].x += int(boss["vel_x"])
                    boss["rect"].y += int(boss["vel_y"])
                    boss["rect"].x = max(boss["arena_left"], min(boss["arena_right"] - boss["rect"].width, boss["rect"].x))
                    if boss["rect"].bottom >= boss["floor_y"]:
                        boss["rect"].bottom = boss["floor_y"]
                        boss["vel_y"] = 0.0
                        boss["vel_x"] = 0.0
                        boss["state"] = "patrol"
                        boss["action_timer"] = 50 if enraged else 75

                elif boss["state"] == "shoot":
                    if boss["action_timer"] == 10:
                        dx_b = player.centerx - boss["rect"].centerx
                        dy_b = player.centery - boss["rect"].centery
                        dist = max(1.0, math.hypot(dx_b, dy_b))
                        spd = 6.2 if enraged else 4.8
                        projectiles.append(
                            {
                                "rect": pygame.Rect(boss["rect"].centerx - 8, boss["rect"].centery - 8, 16, 16),
                                "vx": (dx_b / dist) * spd,
                                "vy": (dy_b / dist) * spd,
                                "life": 140,
                            }
                        )
                    if boss["action_timer"] <= 0:
                        boss["state"] = "patrol"
                        boss["action_timer"] = 55 if enraged else 80

                if boss["rect"].colliderect(player):
                    damage_player()

            # Update boss projectiles
            for proj in projectiles[:]:
                proj["rect"].x += int(round(proj["vx"]))
                proj["rect"].y += int(round(proj["vy"]))
                proj["life"] -= 1
                if proj["rect"].colliderect(player):
                    damage_player()
                    projectiles.remove(proj)
                    continue
                if proj["life"] <= 0 or proj["rect"].top > SCREEN_HEIGHT + 50:
                    projectiles.remove(proj)

            # Check fall or standard goal
            if player.top > SCREEN_HEIGHT + 40:
                game["status"] = "gameover"
            elif game["goal"] and player.colliderect(game["goal"]):
                game["score"] += 500
                completed_levels.add(game["level_idx"])
                unlocked_level_idx = max(unlocked_level_idx, min(len(LEVEL_DEFS) - 1, game["level_idx"] + 1))
                game["status"] = "level_clear"

        # Update sparks
        for spark in sparks[:]:
            spark["x"] += spark["vx"]
            spark["y"] += spark["vy"]
            spark["vy"] += 0.25
            spark["life"] -= 1
            if spark["life"] <= 0:
                sparks.remove(spark)

        # Camera tracking
        target_cam_x = max(0.0, player.centerx - SCREEN_WIDTH * 0.35)
        game["cam_x"] += (target_cam_x - game["cam_x"]) * 0.12
        cam_x = game["cam_x"]

        # Render level
        draw_background(cam_x, ldef["theme"])

        if game["goal"]:
            g_scr = game["goal"].move(-int(cam_x), 0)
            pygame.draw.rect(screen, GOAL_GOLD, (g_scr.x, g_scr.y, 8, g_scr.height))
            pygame.draw.polygon(
                screen,
                PLUME_RED,
                [
                    (g_scr.x + 8, g_scr.y + 4),
                    (g_scr.x + 48, g_scr.y + 18),
                    (g_scr.x + 8, g_scr.y + 32),
                ],
            )

        top_col = STONE_TOP if ldef["theme"] == "stone" else PLATFORM_TOP
        body_col = STONE_BODY if ldef["theme"] == "stone" else PLATFORM_BODY
        for plat in platforms:
            pr = plat.move(-int(cam_x), 0)
            if pr.right < 0 or pr.left > SCREEN_WIDTH:
                continue
            pygame.draw.rect(screen, body_col, pr)
            pygame.draw.rect(screen, top_col, (pr.x, pr.y, pr.width, 12))
            pygame.draw.rect(screen, PLATFORM_BORDER, pr, 2)

        for enemy in enemies:
            if not enemy["alive"]:
                continue
            er = enemy["rect"].move(-int(cam_x), 0)
            pygame.draw.rect(screen, ENEMY_BODY, er, border_radius=6)
            pygame.draw.rect(screen, ENEMY_DARK, er, 2, border_radius=6)
            eye_x = er.right - 12 if enemy["dir"] > 0 else er.x + 6
            pygame.draw.circle(screen, ENEMY_EYE, (eye_x, er.y + 14), 4)

        if boss and boss["alive"]:
            br = boss["rect"].move(-int(cam_x), 0)
            b_fill = BOSS_GLOW if boss["hurt_timer"] > 0 else BOSS_BODY
            pygame.draw.rect(screen, b_fill, br, border_radius=10)
            pygame.draw.rect(screen, BOSS_ARMOR, br, 4, border_radius=10)
            # Crown horns
            pygame.draw.polygon(screen, GOAL_GOLD, [(br.x + 14, br.y), (br.x + 6, br.y - 20), (br.x + 26, br.y)])
            pygame.draw.polygon(screen, GOAL_GOLD, [(br.right - 14, br.y), (br.right - 6, br.y - 20), (br.right - 26, br.y)])
            # Glowing eyes
            eye_ox = br.right - 24 if boss["facing"] == "right" else br.x + 14
            pygame.draw.circle(screen, BOSS_GLOW, (eye_ox, br.y + 34), 6)

            # Boss health bar
            bar_w = 420
            bar_x = SCREEN_WIDTH // 2 - bar_w // 2
            bar_y = SCREEN_HEIGHT - 44
            pygame.draw.rect(screen, BLACK, (bar_x - 3, bar_y - 3, bar_w + 6, 24))
            hp_ratio = max(0.0, boss["hp"] / boss["max_hp"])
            pygame.draw.rect(screen, BOSS_GLOW, (bar_x, bar_y, int(bar_w * hp_ratio), 18))
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, 18), 2)
            b_label = small_font.render(f"OBSIDIAN LORD  ({boss['hp']}/{boss['max_hp']})", True, WHITE)
            screen.blit(b_label, b_label.get_rect(center=(SCREEN_WIDTH // 2, bar_y - 12)))

        for proj in projectiles:
            pr = proj["rect"].move(-int(cam_x), 0)
            pygame.draw.circle(screen, PROJ_COLOR, pr.center, 8)
            pygame.draw.circle(screen, GOAL_GOLD, pr.center, 4)

        p_scr = player.move(-int(cam_x), 0)
        if game["invuln_timer"] == 0 or (game["invuln_timer"] // 3) % 2 == 0:
            screen.blit(knight_sprites[game["facing"]], p_scr.topleft)

        if game["attack_timer"] > 0:
            sword_box = get_sword_hitbox(p_scr, game["facing"])
            progress = 1.0 - (game["attack_timer"] / ATTACK_DURATION)
            pygame.draw.ellipse(screen, SLASH_GLOW, sword_box, 4)

            if game["facing"] == "right":
                angle = -0.7 + progress * 1.4
                hx, hy = p_scr.right - 2, p_scr.centery
            else:
                angle = math.pi + 0.7 - progress * 1.4
                hx, hy = p_scr.left + 2, p_scr.centery

            tip_x = hx + int(math.cos(angle) * 44)
            tip_y = hy + int(math.sin(angle) * 44)
            pygame.draw.line(screen, HILT_GOLD, (hx, hy), (hx + (10 if game["facing"] == "right" else -10), hy), 5)
            pygame.draw.line(screen, BLADE_SILVER, (hx, hy), (tip_x, tip_y), 5)

        for spark in sparks:
            pygame.draw.circle(screen, spark["color"], (int(spark["x"] - cam_x), int(spark["y"])), 4)

        # HUD
        hud_top = font.render(
            f"{ldef['name']}   |   HP: {game['hp']}/{game['max_hp']}   |   Score: {game['score']}",
            True,
            WHITE,
        )
        hud_sub = small_font.render("A/D: Move  |  Space/W: Jump  |  J/Z/Click: Slash  |  M: Map  |  R: Retry", True, WHITE)
        screen.blit(hud_top, (20, 16))
        screen.blit(hud_sub, (20, 48))

        if game["status"] != "playing":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 155))
            screen.blit(overlay, (0, 0))

            if game["status"] == "level_clear":
                is_final = game["level_idx"] == len(LEVEL_DEFS) - 1
                title_str = "Campaign Victory!" if is_final else "Level Cleared!"
                sub_str = "Press Enter for Map  |  R to Replay" if is_final else "Press Enter for Next Level  |  M for Map"
                title_col = GOAL_GOLD
            else:
                title_str = "Defeated"
                sub_str = "Press R to Retry  |  M for Level Map"
                title_col = PLUME_RED

            t_surf = big_font.render(title_str, True, title_col)
            s_surf = font.render(sub_str, True, WHITE)
            screen.blit(t_surf, t_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 28)))
            screen.blit(s_surf, s_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 28)))

    pygame.display.flip()

pygame.quit()