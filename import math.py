import math
import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants (Significantly Expanded Map Size)
SCREEN_WIDTH = 3000
SCREEN_HEIGHT = 2200
FPS = 60

# Colors (Sandy Theme & Custom Projectiles)
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
SAND_BG = (210, 180, 140)  # Sandy desert background color
TEAM_BLUE = (52, 152, 219)
TEAM_RED = (231, 76, 60)
PLAYER_HELMET = (41, 128, 185)
PLAYER_CAP = (39, 174, 96)
BULLET_COLOR = (60, 60, 60)       # Dark grey bullets
ROCKET_COLOR = (34, 110, 34)      # Dark green rockets
GRENADE_COLOR = (50, 50, 50)
OBSTACLE_COLOR = (140, 110, 80)  # Darker sandy-brown obstacles
WINDOW_COLOR = (173, 216, 230)
UI_BG = (40, 40, 60)
HEALTH_GREEN = (46, 204, 113)
HEALTH_RED = (231, 76, 60)
BUTTON_COLOR = (52, 152, 219)
BUTTON_HOVER = (41, 128, 185)
GOLD_COLOR = (241, 196, 15)
RELOAD_COLOR = (243, 156, 18)

# Set up display (Windowed viewport)
screen = pygame.display.set_mode((1500, 950))
pygame.display.set_caption("Team Deathmatch - Desert Sand Arena")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Arial", 42, bold=True)
font_med = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 16, bold=True)


class Camera:

  def __init__(self, width, height):
    self.width = width
    self.height = height
    self.x = 0
    self.y = 0

  def apply(self, entity_x, entity_y):
    return int(entity_x - self.x), int(entity_y - self.y)

  def apply_rect(self, rect):
    return pygame.Rect(
        rect.x - self.x, rect.y - self.y, rect.width, rect.height
    )

  def update(self, target_x, target_y):
    self.x = target_x - 1500 // 2
    self.y = target_y - 950 // 2
    self.x = max(0, min(self.x, self.width - 1500))
    self.y = max(0, min(self.y, self.height - 950))


class Weapon:

  def __init__(
      self, name, cost, damage, fire_rate, pellet_count, spread, is_auto, mag_size, reload_time=90
  ):
    self.name = name
    self.cost = cost
    self.damage = damage
    self.fire_rate = fire_rate
    self.pellet_count = pellet_count
    self.spread = spread
    self.is_auto = is_auto
    self.mag_size = mag_size
    self.reload_time = reload_time


WEAPONS = {
    "Pistol": Weapon(
        name="Pistol",
        cost=0,
        damage=15,
        fire_rate=15,
        pellet_count=1,
        spread=0.0,
        is_auto=False,
        mag_size=16,
        reload_time=70,
    ),
    "Shotgun": Weapon(
        name="Shotgun",
        cost=100,
        damage=15,
        fire_rate=50,
        pellet_count=5,
        spread=0.15,
        is_auto=False,
        mag_size=5,
        reload_time=90,
    ),
    "Assault Rifle": Weapon(
        name="Assault Rifle",
        cost=125,
        damage=25,
        fire_rate=10,
        pellet_count=1,
        spread=0.0,
        is_auto=True,
        mag_size=20,
        reload_time=80,
    ),
    "DMR": Weapon(
        name="DMR",
        cost=200,
        damage=60,
        fire_rate=22,
        pellet_count=1,
        spread=0.0,
        is_auto=False,
        mag_size=10,
        reload_time=85,
    ),
    "Rocket Launcher": Weapon(
        name="Rocket Launcher",
        cost=250,
        damage=100,
        fire_rate=60,
        pellet_count=1,
        spread=0.0,
        is_auto=False,
        mag_size=1,
        reload_time=120,
    ),
    "Minigun": Weapon(
        name="Minigun",
        cost=500,
        damage=25,
        fire_rate=2,
        pellet_count=1,
        spread=0.05,
        is_auto=True,
        mag_size=200,
        reload_time=150,
    ),
}


class Character:

  def __init__(self, x, y, color, team, is_player=False):
    self.x = x
    self.y = y
    self.width = 24
    self.height = 32
    self.color = color
    self.team = team  # "BLUE" or "RED"
    self.speed = 5.2 if is_player else 3.8
    self.base_max_health = 100
    self.max_health = 100
    self.health = 100
    self.is_player = is_player
    self.angle = 0
    self.shoot_cooldown = 0
    self.weapon = WEAPONS["Pistol"] if is_player else random.choice([WEAPONS["Shotgun"], WEAPONS["Assault Rifle"], WEAPONS["DMR"]])
    self.ammo = self.weapon.mag_size if self.weapon else 0
    self.is_reloading = False
    self.reload_timer = 0
    self.infinite_ammo = False  # Cheat flag for infinite magazine
    self.armor_name = "None"
    self.armor_bonus = 0

    self.cash = 200
    self.grenades = 3
    self.max_grenades = 5

    # Animation attributes
    self.walk_cycle = 0.0
    self.is_moving = False

    self.ai_strafe_timer = 0
    self.ai_strafe_dir = 1
    self.tactic = "PUSH"
    self.tactic_timer = 0

    self.wander_target_x = x
    self.wander_target_y = y
    self.wander_timer = 0

  def get_rect(self):
    return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2, self.width, self.height)

  def move(self, dx, dy, obstacles, windows):
    self.is_moving = (dx != 0 or dy != 0)
    if self.is_moving:
      self.walk_cycle += 0.25

    if dx != 0:
      self.x += dx * self.speed
      self.x = max(self.width // 2, min(SCREEN_WIDTH - self.width // 2, self.x))
      rect = self.get_rect()
      for obs in obstacles:
        if rect.colliderect(obs):
          if dx > 0:
            self.x = obs.left - self.width // 2
          else:
            self.x = obs.right + self.width // 2
          rect = self.get_rect()
      for win in windows:
        if win.intact and rect.colliderect(win.rect):
          if dx > 0:
            self.x = win.rect.left - self.width // 2
          else:
            self.x = win.rect.right + self.width // 2
          rect = self.get_rect()

    if dy != 0:
      self.y += dy * self.speed
      self.y = max(self.height // 2 + 75, min(SCREEN_HEIGHT - self.height // 2, self.y))
      rect = self.get_rect()
      for obs in obstacles:
        if rect.colliderect(obs):
          if dy > 0:
            self.y = obs.top - self.height // 2
          else:
            self.y = obs.bottom + self.height // 2
          rect = self.get_rect()
      for win in windows:
        if win.intact and rect.colliderect(win.rect):
          if dy > 0:
            self.y = win.rect.top - self.height // 2
          else:
            self.y = win.rect.bottom + self.height // 2
          rect = self.get_rect()

  def collide_with_rect(self, rect):
    return self.get_rect().colliderect(rect)

  def draw(self, surface, camera):
    cx, cy = camera.apply(self.x, self.y)

    # Leg bobbing offsets during movement
    leg_offset = math.sin(self.walk_cycle) * 5 if self.is_moving else 0

    # Draw rectangular boots/legs
    left_leg_rect = pygame.Rect(cx - 7, cy + 6 + leg_offset, 5, 10)
    right_leg_rect = pygame.Rect(cx + 2, cy + 6 - leg_offset, 5, 10)
    pygame.draw.rect(surface, (70, 50, 30), left_leg_rect, border_radius=2)
    pygame.draw.rect(surface, (70, 50, 30), right_leg_rect, border_radius=2)

    # Main Torso / Body Rectangle (Tactical Vest)
    body_color = (
        PLAYER_HELMET
        if self.is_player
        else (TEAM_BLUE if self.team == "BLUE" else TEAM_RED)
    )
    torso_rect = pygame.Rect(cx - 10, cy - 12, 20, 22)
    pygame.draw.rect(surface, BLACK, (cx - 11, cy - 13, 22, 24), border_radius=4)
    pygame.draw.rect(surface, body_color, torso_rect, border_radius=3)

    # Inner Armor Plate
    armor_color = (50, 50, 60) if not self.is_player else (20, 90, 140)
    plate_rect = pygame.Rect(cx - 6, cy - 8, 12, 14)
    pygame.draw.rect(surface, armor_color, plate_rect, border_radius=2)

    # Helmet / Head Rectangle
    cap_color = PLAYER_CAP if self.is_player else (45, 55, 72)
    head_rect = pygame.Rect(cx - 8, cy - 22, 16, 11)
    pygame.draw.rect(surface, BLACK, (cx - 9, cy - 23, 18, 13), border_radius=3)
    pygame.draw.rect(surface, cap_color, head_rect, border_radius=2)

    # Visor stripe facing aim direction
    visor_dist = 6
    vx = self.x + math.cos(self.angle) * visor_dist
    vy = self.y + math.sin(self.angle) * visor_dist - 16
    cvx, cvy = camera.apply(vx, vy)
    visor_color = GOLD_COLOR if self.is_player else WHITE
    pygame.draw.rect(surface, visor_color, (cvx - 3, cvy - 2, 6, 4), border_radius=1)

    # Weapon & Reload Animations
    if self.weapon:
      w_name = self.weapon.name
      barrel_length = 20
      barrel_thickness = 4

      if w_name == "Shotgun":
        barrel_length = 22
        barrel_thickness = 6
      elif w_name == "Assault Rifle":
        barrel_length = 26
        barrel_thickness = 5
      elif w_name == "DMR":
        barrel_length = 32
        barrel_thickness = 4
      elif w_name == "Rocket Launcher":
        barrel_length = 30
        barrel_thickness = 8
      elif w_name == "Minigun":
        barrel_length = 28
        barrel_thickness = 10

      if self.is_reloading:
        reload_progress = self.reload_timer / self.weapon.reload_time
        recoil_pull = math.sin(reload_progress * math.pi * 4) * 6
        draw_barrel_len = max(6, barrel_length - 12 + recoil_pull)
        
        mag_dist = 18
        mag_x = self.x + math.cos(self.angle + math.pi/2) * mag_dist * (reload_progress)
        mag_y = self.y + math.sin(self.angle + math.pi/2) * mag_dist * (reload_progress)
        cmag_x, cmag_y = camera.apply(mag_x, mag_y)
        pygame.draw.rect(surface, RELOAD_COLOR, (cmag_x - 3, cmag_y - 3, 6, 10), border_radius=2)
      else:
        draw_barrel_len = barrel_length

      bx = self.x + math.cos(self.angle) * draw_barrel_len
      by = self.y + math.sin(self.angle) * draw_barrel_len
      cbx, cby = camera.apply(bx, by)

      # Draw arms holding weapon
      perp_angle = self.angle + math.pi / 2
      arm_offset = 10
      left_arm_x = self.x + math.cos(perp_angle) * arm_offset
      left_arm_y = self.y + math.sin(perp_angle) * arm_offset
      right_arm_x = self.x - math.cos(perp_angle) * arm_offset
      right_arm_y = self.y - math.sin(perp_angle) * arm_offset
      cla_x, cla_y = camera.apply(left_arm_x, left_arm_y)
      cra_x, cra_y = camera.apply(right_arm_x, right_arm_y)

      pygame.draw.line(surface, body_color, (cla_x, cla_y), (cbx, cby), 4)
      pygame.draw.line(surface, body_color, (cra_x, cra_y), (cbx, cby), 4)

      # Weapon barrel
      pygame.draw.line(surface, BLACK, (cx, cy), (cbx, cby), barrel_thickness + 2)
      pygame.draw.line(surface, (180, 180, 190), (cx, cy), (cbx, cby), barrel_thickness)

      if w_name == "DMR":
        scope_x = self.x + math.cos(self.angle) * 16
        scope_y = self.y + math.sin(self.angle) * 16
        csx, csy = camera.apply(scope_x, scope_y)
        pygame.draw.circle(surface, BLACK, (csx, csy), 3)

    if self.is_player:
      arrow_tip_x = self.x
      arrow_tip_y = self.y - 32
      cat_x, cat_y = camera.apply(arrow_tip_x, arrow_tip_y)
      pygame.draw.polygon(
          surface,
          WHITE,
          [
              (cat_x, cat_y + 12),
              (cat_x - 8, cat_y),
              (cat_x + 8, cat_y),
          ],
      )
      pygame.draw.polygon(
          surface,
          BLACK,
          [
              (cat_x, cat_y + 12),
              (cat_x - 8, cat_y),
              (cat_x + 8, cat_y),
          ],
          1,
      )


class Window:

  def __init__(self, rect):
    self.rect = rect
    self.intact = True

  def draw(self, surface, camera):
    crect = camera.apply_rect(self.rect)
    if self.intact:
      pygame.draw.rect(surface, WINDOW_COLOR, crect, border_radius=3)
      pygame.draw.rect(surface, WHITE, crect, 2, border_radius=3)
    else:
      pygame.draw.rect(surface, (90, 100, 110), crect, 2, border_radius=3)


class Bullet:

  def __init__(
      self, x, y, angle, speed, damage, shooter_team, is_player_bullet, is_rocket=False
  ):
    self.x = x
    self.y = y
    self.angle = angle
    self.speed = speed
    self.radius = 8 if is_rocket else 5
    self.damage = damage
    self.shooter_team = shooter_team
    self.is_player_bullet = is_player_bullet
    self.is_rocket = is_rocket
    self.explosion_radius = 180 if is_rocket else 0
    self.active = True

  def update(self, obstacles, windows):
    self.x += math.cos(self.angle) * self.speed
    self.y += math.sin(self.angle) * self.speed

    if (
        self.x < 0
        or self.x > SCREEN_WIDTH
        or self.y < 0
        or self.y > SCREEN_HEIGHT
    ):
      self.active = False
      return

    for obs in obstacles:
      if obs.collidepoint(self.x, self.y):
        self.active = False
        return

    for win in windows:
      if win.intact and win.rect.collidepoint(self.x, self.y):
        win.intact = False
        self.active = False
        return

  def draw(self, surface, camera):
    cx, cy = camera.apply(self.x, self.y)
    color = ROCKET_COLOR if self.is_rocket else BULLET_COLOR
    pygame.draw.circle(surface, color, (cx, cy), self.radius)
    pygame.draw.circle(surface, BLACK, (cx, cy), self.radius, 1)


class Grenade:

  def __init__(self, x, y, target_x, target_y, thrower_team):
    self.x = x
    self.y = y
    self.radius = 7
    self.thrower_team = thrower_team
    self.active = True
    self.fuse = 90
    self.radius_explosion = 120

    angle = math.atan2(target_y - y, target_x - x)
    speed = 7.0
    self.vx = math.cos(angle) * speed
    self.vy = math.sin(angle) * speed

  def update(self, obstacles, windows):
    self.fuse -= 1
    if self.fuse <= 0:
      self.active = False
      return

    self.x += self.vx
    for obs in obstacles:
      if obs.collidepoint(self.x, self.y):
        self.vx = -self.vx
        self.x += self.vx * 2
        break

    self.y += self.vy
    for obs in obstacles:
      if obs.collidepoint(self.x, self.y):
        self.vy = -self.vy
        self.y += self.vy * 2
        break

    for win in windows:
      if win.rect.collidepoint(self.x, self.y):
        if win.intact:
          win.intact = False
        self.vx = -self.vx
        self.vy = -self.vy
        break

    if self.x < 0 or self.x > SCREEN_WIDTH:
      self.vx = -self.vx
    if self.y < 70 or self.y > SCREEN_HEIGHT:
      self.vy = -self.vy

  def draw(self, surface, camera):
    cx, cy = camera.apply(self.x, self.y)
    pygame.draw.circle(surface, GRENADE_COLOR, (cx, cy), self.radius)
    pygame.draw.circle(surface, WHITE, (cx, cy), self.radius, 1)


class ExplosionEffect:

  def __init__(self, x, y, radius):
    self.x = x
    self.y = y
    self.radius = radius
    self.timer = 20

  def update(self):
    self.timer -= 1

  def draw(self, surface, camera):
    if self.timer > 0:
      cx, cy = camera.apply(self.x, self.y)
      surf = pygame.Surface(
          (self.radius * 2, self.radius * 2), pygame.SRCALPHA
      )
      pygame.draw.circle(
          surf, (255, 60, 60, min(200, self.timer * 12)), (self.radius, self.radius), self.radius
      )
      pygame.draw.circle(
          surf,
          (255, 200, 50, min(250, self.timer * 15)),
          (self.radius, self.radius),
          self.radius // 2,
      )
      surface.blit(surf, (int(cx - self.radius), int(cy - self.radius)))


def create_map():
  obstacles = []
  windows = []

  max_attempts = 1000
  target_obstacles = 24

  for _ in range(target_obstacles):
    for attempt in range(max_attempts):
      is_vertical = random.choice([True, False])
      w = random.randint(50, 240) if not is_vertical else random.randint(45, 60)
      h = random.randint(45, 60) if not is_vertical else random.randint(180, 300)

      rx = random.randint(250, SCREEN_WIDTH - 250 - w)
      ry = random.randint(350, SCREEN_HEIGHT - 350 - h)

      candidate_rect = pygame.Rect(rx, ry, w, h)

      buffer = 35
      padded_rect = pygame.Rect(
          candidate_rect.x - buffer,
          candidate_rect.y - buffer,
          candidate_rect.width + (buffer * 2),
          candidate_rect.height + (buffer * 2),
      )

      overlap = False
      for obs in obstacles:
        if padded_rect.colliderect(obs):
          overlap = True
          break

      if not overlap:
        obstacles.append(candidate_rect)
        break

  cover_walls_data = [
      (500, 950, 260),
      (2500, 950, 260),
      (1500, 1100, 400),
      (500, 1600, 260),
      (2500, 1600, 260),
  ]

  for cx, cy, total_w in cover_walls_data:
    side_w = (total_w - 60) // 2
    left_rect = pygame.Rect(cx - total_w // 2, cy, side_w, 40)
    window_rect = pygame.Rect(cx - 30, cy, 60, 40)
    right_rect = pygame.Rect(cx - total_w // 2 + side_w + 60, cy, side_w, 40)

    obstacles.append(left_rect)
    windows.append(Window(window_rect))
    obstacles.append(right_rect)

  return obstacles, windows


def respawn_character(char, obstacles, windows):
  while True:
    char.x = random.randint(200, SCREEN_WIDTH - 200)
    char.y = random.randint(200, SCREEN_HEIGHT - 200)

    stuck = False
    rect = char.get_rect()
    for obs in obstacles:
      if rect.colliderect(obs):
        stuck = True
        break
    if not stuck:
      for win in windows:
        if win.intact and rect.colliderect(win.rect):
          stuck = True
          break

    if not stuck:
      break

  char.health = char.max_health
  if char.weapon:
    char.ammo = char.weapon.mag_size
  char.is_reloading = False
  char.tactic = "PUSH"
  char.tactic_timer = 0
  char.wander_target_x = char.x
  char.wander_target_y = char.y
  char.wander_timer = 0


def draw_health_bar(surface, x, y, w, h, health, max_health, name):
  pygame.draw.rect(surface, (60, 60, 80), (x, y, w, h), border_radius=4)
  ratio = max(0, health / max_health)
  fill_w = int(w * ratio)
  if fill_w > 0:
    pygame.draw.rect(
        surface,
        HEALTH_GREEN if ratio > 0.3 else HEALTH_RED,
        (x, y, fill_w, h),
        border_radius=4,
    )
  pygame.draw.rect(surface, WHITE, (x, y, w, h), 2, border_radius=4)

  label = font_med.render(f"{name}: {int(health)}/{max_health}", True, WHITE)
  surface.blit(label, (x, y - 24))


def draw_minimap(surface, all_chars, obstacles, windows, map_w, map_h):
  mm_width = 220
  mm_height = 154
  mm_x = 1500 - mm_width - 20
  mm_y = 65

  mm_surf = pygame.Surface((mm_width, mm_height), pygame.SRCALPHA)
  mm_surf.fill((190, 160, 120, 140))

  scale_x = mm_width / map_w
  scale_y = mm_height / map_h

  for obs in obstacles:
    ox = int(obs.x * scale_x)
    oy = int(obs.y * scale_y)
    ow = max(2, int(obs.width * scale_x))
    oh = max(2, int(obs.height * scale_y))
    obs_rect = pygame.Rect(ox, oy, ow, oh)
    pygame.draw.rect(mm_surf, (140, 110, 80), obs_rect)
    pygame.draw.rect(mm_surf, BLACK, obs_rect, 1)  # Black outline for walls

  for win in windows:
    wx = int(win.rect.x * scale_x)
    wy = int(win.rect.y * scale_y)
    ww = max(2, int(win.rect.width * scale_x))
    wh = max(2, int(win.rect.height * scale_y))
    pygame.draw.rect(mm_surf, (173, 216, 230), (wx, wy, ww, wh))

  for char in all_chars:
    cx = int(char.x * scale_x)
    cy = int(char.y * scale_y)
    
    if char.is_player:
      dot_color = GOLD_COLOR
      dot_size = 4
    elif char.team == "BLUE":
      dot_color = TEAM_BLUE
      dot_size = 3
    else:
      dot_color = TEAM_RED
      dot_size = 3

    pygame.draw.circle(mm_surf, dot_color, (cx, cy), dot_size)
    pygame.draw.circle(mm_surf, BLACK, (cx, cy), dot_size, 1)  # Black outline for dots

  pygame.draw.rect(mm_surf, WHITE, (0, 0, mm_width, mm_height), 2, border_radius=6)
  surface.blit(mm_surf, (mm_x, mm_y))


def draw_button(surface, text, rect, is_hovered, enabled=True):
  color = (
      (100, 100, 100)
      if not enabled
      else (BUTTON_HOVER if is_hovered else BUTTON_COLOR)
  )
  pygame.draw.rect(surface, color, rect, border_radius=8)
  pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)

  text_surf = font_med.render(text, True, WHITE if enabled else (180, 180, 180))
  surface.blit(
      text_surf,
      (
          rect.centerx - text_surf.get_width() // 2,
          rect.centery - text_surf.get_height() // 2,
      ),
  )


def main():
  # 5v5 Team Setup
  player = Character(
      SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150, TEAM_BLUE, "BLUE", is_player=True
  )
  blue_bot_1 = Character(SCREEN_WIDTH // 4, SCREEN_HEIGHT - 150, TEAM_BLUE, "BLUE", is_player=False)
  blue_bot_2 = Character(SCREEN_WIDTH // 3, SCREEN_HEIGHT - 150, TEAM_BLUE, "BLUE", is_player=False)
  blue_bot_3 = Character(2 * SCREEN_WIDTH // 3, SCREEN_HEIGHT - 150, TEAM_BLUE, "BLUE", is_player=False)
  blue_bot_4 = Character(3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT - 150, TEAM_BLUE, "BLUE", is_player=False)

  red_bot_1 = Character(SCREEN_WIDTH // 5, 150, TEAM_RED, "RED", is_player=False)
  red_bot_2 = Character(2 * SCREEN_WIDTH // 5, 150, TEAM_RED, "RED", is_player=False)
  red_bot_3 = Character(SCREEN_WIDTH // 2, 150, TEAM_RED, "RED", is_player=False)
  red_bot_4 = Character(3 * SCREEN_WIDTH // 5, 150, TEAM_RED, "RED", is_player=False)
  red_bot_5 = Character(4 * SCREEN_WIDTH // 5, 150, TEAM_RED, "RED", is_player=False)

  all_chars = [
      player,
      blue_bot_1, blue_bot_2, blue_bot_3, blue_bot_4,
      red_bot_1, red_bot_2, red_bot_3, red_bot_4, red_bot_5
  ]

  obstacles, windows = create_map()
  camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
  bullets = []
  grenades = []
  explosions = []

  game_state = "SHOP"
  winner_text = ""
  mouse_previously_pressed = False
  match_started = False
  cheat_buffer = ""

  blue_team_kills = 0
  red_team_kills = 0
  kill_goal = 50

  panel_w, panel_h = 450, 720
  panel_x = 1500 // 2 - panel_w // 2
  panel_y = 950 // 2 - panel_h // 2 + 10

  btn_w, btn_h = 410, 34
  btn_pistol = pygame.Rect(panel_x + 20, panel_y + 105, btn_w, btn_h)
  btn_shotgun = pygame.Rect(panel_x + 20, panel_y + 143, btn_w, btn_h)
  btn_ar = pygame.Rect(panel_x + 20, panel_y + 181, btn_w, btn_h)
  btn_dmr = pygame.Rect(panel_x + 20, panel_y + 219, btn_w, btn_h)
  btn_rocket = pygame.Rect(panel_x + 20, panel_y + 257, btn_w, btn_h)

  btn_light = pygame.Rect(panel_x + 20, panel_y + 330, btn_w, btn_h)
  btn_med = pygame.Rect(panel_x + 20, panel_y + 370, btn_w, btn_h)
  btn_heavy = pygame.Rect(panel_x + 20, panel_y + 410, btn_w, btn_h)

  btn_grenade = pygame.Rect(panel_x + 20, panel_y + 480, btn_w, btn_h)
  btn_ready = pygame.Rect(panel_x + 20, panel_y + 570, btn_w, 55)

  while True:
    mouse_pos = pygame.mouse.get_pos()
    mouse_clicks = pygame.mouse.get_pressed()
    left_click = mouse_clicks[0]

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_b:
          if game_state == "PLAYING":
            game_state = "SHOP"
          elif game_state == "SHOP" and match_started:
            game_state = "PLAYING"

        if game_state == "PLAYING":
          if event.key == pygame.K_r:
            if (
                not player.is_reloading
                and player.weapon
                and player.ammo < player.weapon.mag_size
            ):
              player.is_reloading = True
              player.reload_timer = player.weapon.reload_time
          elif event.key == pygame.K_g:
            if player.grenades > 0:
              player.grenades -= 1
              world_mouse_x = mouse_pos[0] + camera.x
              world_mouse_y = mouse_pos[1] + camera.y
              grenades.append(
                  Grenade(
                      player.x,
                      player.y,
                      world_mouse_x,
                      world_mouse_y,
                      player.team,
                  )
              )

        if event.unicode.isalpha():
          cheat_buffer += event.unicode.upper()
          if len(cheat_buffer) > 20:
            cheat_buffer = cheat_buffer[-20:]
          
          if "RPGRPGRPG" in cheat_buffer:
            player.cash += 1000
            cheat_buffer = ""
          elif "MINIGUN" in cheat_buffer:
            player.weapon = WEAPONS["Minigun"]
            player.ammo = player.weapon.mag_size
            cheat_buffer = ""
          elif "MAG" in cheat_buffer:
            player.infinite_ammo = True
            if player.weapon:
              player.ammo = player.weapon.mag_size
            cheat_buffer = ""
          elif "FIRERATE" in cheat_buffer:
            if player.weapon:
              player.weapon.fire_rate = max(1, player.weapon.fire_rate // 2)
            cheat_buffer = ""

        if game_state == "GAMEOVER" and event.key == pygame.K_r:
          blue_team_kills = 0
          red_team_kills = 0
          player.cash = 200
          player.max_health = 100
          player.health = 100
          player.armor_name = "None"
          player.armor_bonus = 0
          player.weapon = WEAPONS["Pistol"]
          player.ammo = player.weapon.mag_size
          player.infinite_ammo = False
          player.grenades = 3
          match_started = False

          obstacles, windows = create_map()
          for char in all_chars:
            char.health = char.max_health
          for char in all_chars:
            respawn_character(char, obstacles, windows)
          bullets.clear()
          grenades.clear()
          explosions.clear()
          game_state = "SHOP"

    should_update_game = game_state == "PLAYING" or (
        game_state == "SHOP" and match_started
    )

    if should_update_game and game_state == "PLAYING":
      keys = pygame.key.get_pressed()
      dx, dy = 0, 0
      if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        dx = -1
      if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        dx = 1
      if keys[pygame.K_w] or keys[pygame.K_UP]:
        dy = -1
      if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        dy = 1

      if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

      player.move(dx, dy, obstacles, windows)
      world_mouse_x = mouse_pos[0] + camera.x
      world_mouse_y = mouse_pos[1] + camera.y
      player.angle = math.atan2(world_mouse_y - player.y, world_mouse_x - player.x)

      if player.is_reloading:
        player.reload_timer -= 1
        if player.reload_timer <= 0 and player.weapon:
          player.ammo = player.weapon.mag_size
          player.is_reloading = False

      can_shoot = False
      if player.weapon and not player.is_reloading and (player.ammo > 0 or player.infinite_ammo):
        if player.weapon.is_auto:
          if left_click:
            can_shoot = True
        else:
          if left_click and not mouse_previously_pressed:
            can_shoot = True

      if (
          player.weapon
          and player.ammo <= 0
          and not player.infinite_ammo
          and not player.is_reloading
          and left_click
          and not mouse_previously_pressed
      ):
        player.is_reloading = True
        player.reload_timer = player.weapon.reload_time

      if can_shoot and player.shoot_cooldown == 0:
        w_name = player.weapon.name
        if w_name == "Rocket Launcher":
          bullet_speed = 40  # Rocket speed turned down to 40
          is_rocket = True
        elif w_name == "DMR":
          bullet_speed = 60
          is_rocket = False
        else:
          bullet_speed = 25
          is_rocket = False

        for i in range(player.weapon.pellet_count):
          offset_angle = player.angle
          if player.weapon.pellet_count > 1:
            spread_step = player.weapon.spread / (
                player.weapon.pellet_count - 1
            )
            offset_angle = (
                player.angle - (player.weapon.spread / 2) + (i * spread_step)
            )

          bx = player.x + math.cos(offset_angle) * 25
          by = player.y + math.sin(offset_angle) * 25
          bullets.append(
              Bullet(
                  bx,
                  by,
                  offset_angle,
                  speed=bullet_speed,
                  damage=player.weapon.damage,
                  shooter_team=player.team,
                  is_player_bullet=True,
                  is_rocket=is_rocket,
              )
          )
        if not player.infinite_ammo:
          player.ammo -= 1
        else:
          player.ammo = player.weapon.mag_size
        player.shoot_cooldown = player.weapon.fire_rate

      if player.shoot_cooldown > 0:
        player.shoot_cooldown -= 1

    if should_update_game:
      camera.update(player.x, player.y)
      bots = [
          blue_bot_1, blue_bot_2, blue_bot_3, blue_bot_4,
          red_bot_1, red_bot_2, red_bot_3, red_bot_4, red_bot_5
      ]
      for bot in bots:
        enemies = [c for c in all_chars if c.team != bot.team]
        if not enemies:
          continue
        
        target = min(
            enemies, key=lambda e: math.hypot(e.x - bot.x, e.y - bot.y)
        )
        dist_to_target = math.hypot(target.x - bot.x, target.y - bot.y)

        if dist_to_target > 500:
          if bot.wander_timer <= 0:
            bot.wander_target_x = random.randint(150, SCREEN_WIDTH - 150)
            bot.wander_target_y = random.randint(150, SCREEN_HEIGHT - 150)
            bot.wander_timer = random.randint(150, 300)
          else:
            bot.wander_timer -= 1

          w_angle = math.atan2(bot.wander_target_y - bot.y, bot.wander_target_x - bot.x)
          bdx = math.cos(w_angle)
          bdy = math.sin(w_angle)
          bot.move(bdx, bdy, obstacles, windows)
          bot.angle = w_angle
        else:
          if bot.tactic_timer <= 0:
            bot.tactic = random.choices(
                ["PUSH", "HOLD", "RETREAT"], weights=[60, 25, 15], k=1
            )[0]
            bot.tactic_timer = random.randint(60, 150)
          else:
            bot.tactic_timer -= 1

          if bot.tactic == "PUSH":
            ideal_dist = 120
            forward_speed = 1.0
          elif bot.tactic == "RETREAT":
            ideal_dist = 450
            forward_speed = 0.5
          else:
            ideal_dist = 280
            forward_speed = 0.8

          bdx, bdy = 0, 0
          if dist_to_target < ideal_dist - 40:
            bdy = -forward_speed if bot.team == "BLUE" else forward_speed
          elif dist_to_target > ideal_dist + 40:
            bdy = forward_speed if bot.team == "BLUE" else -forward_speed

          if bot.ai_strafe_timer <= 0:
            bot.ai_strafe_dir = random.choice([-1, 1])
            bot.ai_strafe_timer = random.randint(40, 90)
          else:
            bot.ai_strafe_timer -= 1

          bdx = bot.ai_strafe_dir * 0.9
          bot.move(bdx, bdy, obstacles, windows)
          bot.angle = math.atan2(target.y - bot.y, target.x - bot.x)

        if bot.is_reloading:
          bot.reload_timer -= 1
          if bot.reload_timer <= 0 and bot.weapon:
            bot.ammo = bot.weapon.mag_size
            bot.is_reloading = False

        if bot.weapon and bot.ammo <= 0 and not bot.is_reloading:
          bot.is_reloading = True
          bot.reload_timer = bot.weapon.reload_time

        if (
            bot.weapon
            and not bot.is_reloading
            and bot.ammo > 0
            and bot.shoot_cooldown == 0
        ):
          bw_name = bot.weapon.name
          if bw_name == "DMR":
            bot_bullet_speed = 60
          else:
            bot_bullet_speed = 25

          for i in range(bot.weapon.pellet_count):
            offset_angle = bot.angle
            if bot.weapon.pellet_count > 1:
              spread_step = bot.weapon.spread / (bot.weapon.pellet_count - 1)
              offset_angle = (
                  bot.angle - (bot.weapon.spread / 2) + (i * spread_step)
              )

            bx = bot.x + math.cos(offset_angle) * 25
            by = bot.y + math.sin(offset_angle) * 25
            bot_damage = bot.weapon.damage // 2
            bullets.append(
                Bullet(
                    bx,
                    by,
                    offset_angle,
                    speed=bot_bullet_speed,
                    damage=bot_damage,
                    shooter_team=bot.team,
                    is_player_bullet=False,
                    is_rocket=False,
                )
            )
          bot.ammo -= 1
          bot.shoot_cooldown = bot.weapon.fire_rate + random.randint(10, 25)
        elif bot.shoot_cooldown > 0:
          bot.shoot_cooldown -= 1

      for g in grenades[:]:
        g.update(obstacles, windows)
        if not g.active:
          explosions.append(
              ExplosionEffect(g.x, g.y, g.radius_explosion)
          )

          for char in all_chars:
            dist = math.hypot(g.x - char.x, g.y - char.y)
            if dist < g.radius_explosion:
              char.health = 0

              if g.thrower_team == "BLUE":
                if char.team == "RED":
                  blue_team_kills += 1
                  if char.is_player:
                    player.cash += 10
                else:
                  red_team_kills += 1
              else:
                if char.team == "BLUE":
                  red_team_kills += 1
                else:
                  blue_team_kills += 1

              respawn_character(char, obstacles, windows)

              if blue_team_kills >= kill_goal:
                game_state = "GAMEOVER"
                winner_text = "BLUE TEAM WINS!"
              elif red_team_kills >= kill_goal:
                game_state = "GAMEOVER"
                winner_text = "RED TEAM WINS!"

          grenades.remove(g)

      for exp in explosions[:]:
        exp.update()
        if exp.timer <= 0:
          explosions.remove(exp)

      for bullet in bullets[:]:
        bullet.update(obstacles, windows)
        
        hit_occurred = False
        if bullet.is_rocket:
          for char in all_chars:
            if char.team == bullet.shooter_team:
              continue
            dist = math.hypot(bullet.x - char.x, bullet.y - char.y)
            if dist < 15 + bullet.radius:
              bullet.active = True
              break

        if not bullet.active:
          if bullet.is_rocket:
            explosions.append(ExplosionEffect(bullet.x, bullet.y, bullet.explosion_radius))
            for char in all_chars:
              dist = math.hypot(bullet.x - char.x, bullet.y - char.y)
              if dist < bullet.explosion_radius:
                char.health = 0
                if bullet.shooter_team == "BLUE":
                  if char.team == "RED":
                    blue_team_kills += 1
                    if char.is_player == False and bullet.is_player_bullet:
                      player.cash += 10
                  else:
                    red_team_kills += 1
                else:
                  if char.team == "BLUE":
                    red_team_kills += 1
                  else:
                    blue_team_kills += 1

                respawn_character(char, obstacles, windows)

                if blue_team_kills >= kill_goal:
                  game_state = "GAMEOVER"
                  winner_text = "BLUE TEAM WINS!"
                elif red_team_kills >= kill_goal:
                  game_state = "GAMEOVER"
                  winner_text = "RED TEAM WINS!"

          bullets.remove(bullet)
          continue

        for char in all_chars:
          if char.team == bullet.shooter_team:
            continue

          dist = math.hypot(bullet.x - char.x, bullet.y - char.y)
          if dist < 15 + bullet.radius:
            char.health -= bullet.damage
            if bullet.is_rocket:
              char.health = 0
            
            if bullet.is_rocket:
              explosions.append(ExplosionEffect(bullet.x, bullet.y, bullet.explosion_radius))
              for c_exp in all_chars:
                d_exp = math.hypot(bullet.x - c_exp.x, bullet.y - c_exp.y)
                if d_exp < bullet.explosion_radius:
                  c_exp.health = 0
                  if bullet.shooter_team == "BLUE":
                    if c_exp.team == "RED":
                      blue_team_kills += 1
                      if c_exp.is_player == False and bullet.is_player_bullet:
                        player.cash += 10
                    else:
                      red_team_kills += 1
                  else:
                    if c_exp.team == "BLUE":
                      red_team_kills += 1
                    else:
                      blue_team_kills += 1
                  respawn_character(c_exp, obstacles, windows)

                  if blue_team_kills >= kill_goal:
                    game_state = "GAMEOVER"
                    winner_text = "BLUE TEAM WINS!"
                  elif red_team_kills >= kill_goal:
                    game_state = "GAMEOVER"
                    winner_text = "RED TEAM WINS!"

            bullets.remove(bullet)
            hit_occurred = True

            if not bullet.is_rocket and char.health <= 0:
              if bullet.shooter_team == "BLUE":
                blue_team_kills += 1
                if char.is_player == False:
                  if bullet.is_player_bullet:
                    player.cash += 10
              else:
                red_team_kills += 1

              respawn_character(char, obstacles, windows)

              if blue_team_kills >= kill_goal:
                game_state = "GAMEOVER"
                winner_text = "BLUE TEAM WINS!"
              elif red_team_kills >= kill_goal:
                game_state = "GAMEOVER"
                winner_text = "RED TEAM WINS!"
            break
        if hit_occurred:
          continue

    screen.fill(SAND_BG)

    for win in windows:
      win.draw(screen, camera)

    for obs in obstacles:
      crect = camera.apply_rect(obs)
      pygame.draw.rect(screen, OBSTACLE_COLOR, crect, border_radius=4)
      pygame.draw.rect(screen, (100, 75, 50), crect, 2, border_radius=4)

    for char in all_chars:
      char.draw(screen, camera)

    for bullet in bullets:
      bullet.draw(screen, camera)

    for g in grenades:
      g.draw(screen, camera)

    for exp in explosions:
      exp.draw(screen, camera)

    # Top Bar (Score & Cash)
    pygame.draw.rect(screen, UI_BG, (0, 0, 1500, 50))
    pygame.draw.line(screen, WHITE, (0, 50), (1500, 50), 2)

    score_str = f"BLUE: {blue_team_kills}   vs   RED: {red_team_kills} (Goal: {kill_goal})"
    score_surf = font_med.render(score_str, True, WHITE)
    screen.blit(
        score_surf, (1500 // 2 - score_surf.get_width() // 2, 14)
    )

    cash_str = f"CASH: ${player.cash}"
    cash_surf = font_med.render(cash_str, True, GOLD_COLOR)
    screen.blit(cash_surf, (20, 14))

    shop_hint = font_small.render(
        "Press 'B' to toggle Shop", True, (180, 220, 255)
    )
    screen.blit(shop_hint, (1500 - 210, 16))

    # --- TOP RIGHT TRANSPARENT MINI-MAP ---
    draw_minimap(screen, all_chars, obstacles, windows, SCREEN_WIDTH, SCREEN_HEIGHT)

    # --- BOTTOM LEFT HUD: Health Bar & Ammo ---
    draw_health_bar(
        screen,
        30,
        950 - 65,
        220,
        22,
        player.health,
        player.max_health,
        f"Player ({player.weapon.name if player.weapon else 'None'})",
    )

    p_ammo_text = (
        ("AMMO: INF" if player.infinite_ammo else f"AMMO: {player.ammo}/{player.weapon.mag_size}")
        if player.weapon and not player.is_reloading
        else ("RELOADING..." if player.is_reloading else "NO WEAPON")
    )
    p_ammo_color = RELOAD_COLOR if player.is_reloading else WHITE
    p_ammo_surf = font_med.render(p_ammo_text, True, p_ammo_color)
    screen.blit(p_ammo_surf, (30, 950 - 32))

    # --- BOTTOM RIGHT HUD: Grenades & Counter ---
    grenades_count_str = f"GRENADES: {player.grenades} / {player.max_grenades}"
    grenades_count_surf = font_small.render(grenades_count_str, True, (200, 200, 220))
    screen.blit(
        grenades_count_surf,
        (1500 - grenades_count_surf.get_width() - 30, 950 - 55),
    )

    grenades_str = "THROW [G]"
    grenades_surf = font_med.render(grenades_str, True, (243, 156, 18))
    screen.blit(
        grenades_surf,
        (1500 - grenades_surf.get_width() - 30, 950 - 32),
    )

    if game_state == "SHOP":
      overlay = pygame.Surface((1500, 950), pygame.SRCALPHA)
      overlay.fill((10, 10, 20, 180))
      screen.blit(overlay, (0, 0))

      pygame.draw.rect(
          screen, (30, 30, 45), (panel_x, panel_y, panel_w, panel_h), border_radius=12
      )
      pygame.draw.rect(
          screen, WHITE, (panel_x, panel_y, panel_w, panel_h), 2, border_radius=12
      )

      title_surf = font_large.render("ARMORY SHOP", True, WHITE)
      screen.blit(
          title_surf, (1500 // 2 - title_surf.get_width() // 2, panel_y + 15)
      )

      cash_surf = font_med.render(f"Cash: ${player.cash}", True, GOLD_COLOR)
      screen.blit(cash_surf, (panel_x + 25, panel_y + 65))

      w_label = font_small.render("WEAPONS (Select One):", True, (180, 180, 200))
      screen.blit(w_label, (panel_x + 25, panel_y + 85))

      a_label = font_small.render("ARMOR UPGRADES:", True, (180, 180, 200))
      screen.blit(a_label, (panel_x + 25, panel_y + 310))

      g_label = font_small.render("EQUIPMENT:", True, (180, 180, 200))
      screen.blit(g_label, (panel_x + 25, panel_y + 460))

      for rect, w_name in [
          (btn_pistol, "Pistol"),
          (btn_shotgun, "Shotgun"),
          (btn_ar, "Assault Rifle"),
          (btn_dmr, "DMR"),
          (btn_rocket, "Rocket Launcher"),
      ]:
        w_obj = WEAPONS[w_name]
        owned_tag = (
            " [EQUIPPED]"
            if player.weapon and player.weapon.name == w_name
            else (f" (Free)" if w_obj.cost == 0 else f" (${w_obj.cost})")
        )
        is_hover = rect.collidepoint(mouse_pos)
        draw_button(
            surface=screen,
            text=f"{w_name}{owned_tag} (Mag: {w_obj.mag_size})",
            rect=rect,
            is_hovered=is_hover,
        )

        if left_click and not mouse_previously_pressed and is_hover:
          current_cost = w_obj.cost
          if player.weapon:
            current_cost -= player.weapon.cost

          if player.cash >= current_cost:
            player.cash -= current_cost
            player.weapon = w_obj
            player.ammo = w_obj.mag_size

      armor_opts = [
          (btn_light, "Light Armor", 25, 10),
          (btn_med, "Medium Armor", 50, 25),
          (btn_heavy, "Heavy Armor", 100, 75),
      ]
      for rect, a_name, cost, bonus in armor_opts:
        is_owned = player.armor_name == a_name
        tag = " [ACTIVE]" if is_owned else f" (+{bonus} HP) - ${cost}"
        is_hover = rect.collidepoint(mouse_pos)
        draw_button(
            surface=screen,
            text=f"{a_name}{tag}",
            rect=rect,
            is_hovered=is_hover,
            enabled=not is_owned,
        )

        if (
            left_click
            and not mouse_previously_pressed
            and is_hover
            and not is_owned
        ):
          if player.cash >= cost:
            player.cash -= cost
            player.max_health -= player.armor_bonus
            player.armor_name = a_name
            player.armor_bonus = bonus
            player.max_health += bonus
            player.health = player.max_health

      g_hover = btn_grenade.collidepoint(mouse_pos)
      can_buy_grenade = player.cash >= 50 and player.grenades < player.max_grenades
      grenade_btn_text = (
          f"Buy Grenade (+1) - $50 (Max {player.max_grenades})"
          if player.grenades < player.max_grenades
          else "GRENADES FULL (MAX 5)"
      )
      draw_button(
          surface=screen,
          text=grenade_btn_text,
          rect=btn_grenade,
          is_hovered=g_hover,
          enabled=can_buy_grenade,
      )
      if (
          left_click
          and not mouse_previously_pressed
          and g_hover
          and can_buy_grenade
      ):
        player.cash -= 50
        player.grenades += 1

      ready_text = "RESUME BATTLE" if match_started else "START BATTLE"
      is_ready_hover = btn_ready.collidepoint(mouse_pos)
      ready_enabled = player.weapon is not None
      draw_button(
          surface=screen,
          text=ready_text,
          rect=btn_ready,
          is_hovered=is_ready_hover,
          enabled=ready_enabled,
      )

      if (
          left_click
          and not mouse_previously_pressed
          and is_ready_hover
          and ready_enabled
      ):
        if not match_started:
          bot_allowed_weapons = [
              WEAPONS["Shotgun"],
              WEAPONS["Assault Rifle"],
              WEAPONS["DMR"],
          ]
          for bot in [
              blue_bot_1, blue_bot_2, blue_bot_3, blue_bot_4,
              red_bot_1, red_bot_2, red_bot_3, red_bot_4, red_bot_5
          ]:
            bot.weapon = random.choice(bot_allowed_weapons)
            bot.ammo = bot.weapon.mag_size
            bot_armor = random.choice([
                ("None", 0, 0),
                ("Light Armor", 25, 10),
                ("Medium Armor", 50, 25),
                ("Heavy Armor", 100, 75),
            ])
            bot.armor_name = bot_armor[0]
            bot.armor_bonus = bot_armor[1]
            bot.max_health = bot.base_max_health + bot.armor_bonus
            bot.health = bot.max_health

          obstacles, windows = create_map()
          player.grenades = 3
          for char in all_chars:
            respawn_character(char, obstacles, windows)
          match_started = True

        game_state = "PLAYING"

    elif game_state == "GAMEOVER":
      overlay = pygame.Surface((1500, 950), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 190))
      screen.blit(overlay, (0, 0))

      win_surf = font_large.render(winner_text, True, WHITE)
      screen.blit(
          win_surf,
          (
              1500 // 2 - win_surf.get_width() // 2,
              950 // 2 - 60,
          ),
      )

      restart_surf = font_med.render(
          "Press 'R' to Return to Armory Shop", True, (200, 200, 200)
      )
      screen.blit(
          restart_surf,
          (
              1500 // 2 - restart_surf.get_width() // 2,
              950 // 2 + 15,
          ),
      )

    mouse_previously_pressed = left_click
    pygame.display.flip()
    clock.tick(FPS)


if __name__ == "__main__":
  main()