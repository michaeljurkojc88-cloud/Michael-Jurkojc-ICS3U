import math
import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1300
SCREEN_HEIGHT = 900
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
PLAYER_COLOR = (0, 200, 255)
ENEMY_COLOR = (255, 70, 70)
BULLET_COLOR = (255, 255, 0)
OBSTACLE_COLOR = (100, 110, 130)
WINDOW_COLOR = (173, 216, 230)  # Light blue glass
UI_BG = (40, 40, 60)
HEALTH_GREEN = (46, 204, 113)
HEALTH_RED = (231, 76, 60)
BUTTON_COLOR = (52, 152, 219)
BUTTON_HOVER = (41, 128, 185)
GOLD_COLOR = (241, 196, 15)
RELOAD_COLOR = (243, 156, 18)

# Set up display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(
    "1v1 Shooter vs Computer - AI Reload & Solid Windows"
)
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Arial", 42, bold=True)
font_med = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 16, bold=True)


class Weapon:

  def __init__(
      self, name, cost, damage, fire_rate, pellet_count, spread, is_auto, mag_size
  ):
    self.name = name
    self.cost = cost
    self.damage = damage
    self.fire_rate = fire_rate
    self.pellet_count = pellet_count
    self.spread = spread
    self.is_auto = is_auto
    self.mag_size = mag_size


WEAPONS = {
    "Shotgun": Weapon(
        name="Shotgun",
        cost=100,
        damage=15,
        fire_rate=50,
        pellet_count=5,
        spread=0.15,
        is_auto=False,
        mag_size=5,
    ),
    "Assault Rifle": Weapon(
        name="Assault Rifle",
        cost=125,
        damage=25,
        fire_rate=10,
        pellet_count=1,
        spread=0.0,
        is_auto=True,
        mag_size=30,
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
    ),
}


class Player:

  def __init__(self, x, y, color, is_player=True):
    self.x = x
    self.y = y
    self.radius = 18
    self.color = color
    self.speed = 4.0
    self.base_max_health = 100
    self.max_health = 100
    self.health = 100
    self.lives = 3
    self.cash = 250
    self.is_player = is_player
    self.angle = 0
    self.shoot_cooldown = 0
    self.weapon = None
    self.ammo = 0
    self.is_reloading = False
    self.reload_timer = 0
    self.armor_name = "None"
    self.armor_bonus = 0

    # AI tactical behavior variables
    self.ai_strafe_timer = 0
    self.ai_strafe_dir = 1

  def move(self, dx, dy, obstacles, windows):
    # Move X with collision (obstacles + windows permanently solid)
    self.x += dx * self.speed
    self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
    for obs in obstacles:
      if self.collide_with_rect(obs):
        self.x -= dx * self.speed
    for win in windows:
      if self.collide_with_rect(win.rect):
        self.x -= dx * self.speed

    # Move Y with collision (obstacles + windows permanently solid)
    self.y += dy * self.speed
    self.y = max(self.radius + 75, min(SCREEN_HEIGHT - self.radius, self.y))
    for obs in obstacles:
      if self.collide_with_rect(obs):
        self.y -= dy * self.speed
    for win in windows:
      if self.collide_with_rect(win.rect):
        self.y -= dy * self.speed

  def collide_with_rect(self, rect):
    closest_x = max(rect.left, min(self.x, rect.right))
    closest_y = max(rect.top, min(self.y, rect.bottom))
    distance_x = self.x - closest_x
    distance_y = self.y - closest_y
    return (distance_x**2 + distance_y**2) < (self.radius**2)

  def draw(self, surface):
    pygame.draw.circle(
        surface, BLACK, (int(self.x), int(self.y)), self.radius + 2
    )
    pygame.draw.circle(
        surface, self.color, (int(self.x), int(self.y)), self.radius
    )

    visor_dist = 8
    vx = self.x + math.cos(self.angle) * visor_dist
    vy = self.y + math.sin(self.angle) * visor_dist
    pygame.draw.circle(surface, WHITE, (int(vx), int(vy)), 6)
    pygame.draw.circle(surface, BLACK, (int(vx), int(vy)), 6, 1)

    barrel_length = 26
    bx = self.x + math.cos(self.angle) * barrel_length
    by = self.y + math.sin(self.angle) * barrel_length
    pygame.draw.line(surface, BLACK, (self.x, self.y), (bx, by), 5)


class Window:

  def __init__(self, rect):
    self.rect = rect
    self.intact = True

  def draw(self, surface):
    if self.intact:
      pygame.draw.rect(surface, WINDOW_COLOR, self.rect, border_radius=3)
      pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=3)
    else:
      # Broken window frame remains visible as a solid barrier
      pygame.draw.rect(surface, (90, 100, 110), self.rect, 2, border_radius=3)


class Bullet:

  def __init__(self, x, y, angle, speed, damage, is_player_bullet):
    self.x = x
    self.y = y
    self.angle = angle
    self.speed = speed
    self.radius = 5
    self.damage = damage
    self.is_player_bullet = is_player_bullet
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
        win.intact = False  # Break glass window on hit, bullet continues flying
        return

  def draw(self, surface):
    pygame.draw.circle(
        surface, BULLET_COLOR, (int(self.x), int(self.y)), self.radius
    )
    pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), self.radius, 1)


def create_map():
  obstacles = [
      pygame.Rect(250, 200, 130, 45),
      pygame.Rect(920, 200, 130, 45),
      pygame.Rect(200, 450, 110, 45),
      pygame.Rect(990, 450, 110, 45),
      pygame.Rect(450, 680, 140, 45),
      pygame.Rect(710, 680, 140, 45),
      pygame.Rect(575, 320, 150, 45),
  ]

  windows = []
  cover_walls_data = [
      (220, 320, 180),
      (900, 320, 180),
      (520, 520, 260),
  ]

  for cx, cy, total_w in cover_walls_data:
    side_w = (total_w - 60) // 2
    obstacles.append(pygame.Rect(cx - total_w // 2, cy, side_w, 35))
    windows.append(Window(pygame.Rect(cx - 30, cy, 60, 35)))
    obstacles.append(
        pygame.Rect(cx - total_w // 2 + side_w + 60, cy, side_w, 35)
    )

  return obstacles, windows


def reset_positions(player, enemy):
  player.x = SCREEN_WIDTH // 2
  player.y = SCREEN_HEIGHT - 100
  enemy.x = SCREEN_WIDTH // 2
  enemy.y = 130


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
  player = Player(
      SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, PLAYER_COLOR, is_player=True
  )
  enemy = Player(SCREEN_WIDTH // 2, 130, ENEMY_COLOR, is_player=False)
  obstacles, windows = create_map()
  bullets = []

  game_state = "SHOP"  # 'SHOP', 'PLAYING', 'GAMEOVER'
  winner_text = ""
  mouse_previously_pressed = False

  panel_w, panel_h = 450, 600
  panel_x = SCREEN_WIDTH // 2 - panel_w // 2
  panel_y = SCREEN_HEIGHT // 2 - panel_h // 2 + 20

  btn_w, btn_h = 410, 45
  btn_shotgun = pygame.Rect(panel_x + 20, panel_y + 110, btn_w, btn_h)
  btn_ar = pygame.Rect(panel_x + 20, panel_y + 165, btn_w, btn_h)
  btn_dmr = pygame.Rect(panel_x + 20, panel_y + 220, btn_w, btn_h)

  btn_light = pygame.Rect(panel_x + 20, panel_y + 345, btn_w, btn_h)
  btn_med = pygame.Rect(panel_x + 20, panel_y + 400, btn_w, btn_h)
  btn_heavy = pygame.Rect(panel_x + 20, panel_y + 455, btn_w, btn_h)

  btn_ready = pygame.Rect(panel_x + 20, panel_y + 525, btn_w, 55)

  while True:
    mouse_pos = pygame.mouse.get_pos()
    mouse_clicks = pygame.mouse.get_pressed()
    left_click = mouse_clicks[0]

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if game_state == "PLAYING":
        if event.type == pygame.KEYDOWN:
          if event.key == pygame.K_r:
            if (
                not player.is_reloading
                and player.ammo < player.weapon.mag_size
            ):
              player.is_reloading = True
              player.reload_timer = 55

      if game_state == "GAMEOVER" and event.type == pygame.KEYDOWN:
        if event.key == pygame.K_r:
          player.lives = 3
          player.cash = 250
          player.max_health = 100
          player.health = 100
          player.armor_name = "None"
          player.armor_bonus = 0
          player.weapon = None

          enemy.lives = 3
          enemy.max_health = 100
          enemy.health = 100
          enemy.armor_name = "None"
          enemy.armor_bonus = 0

          obstacles, windows = create_map()
          reset_positions(player, enemy)
          bullets.clear()
          game_state = "SHOP"

    # --- SHOP STATE LOGIC ---
    if game_state == "SHOP":
      screen.fill(BLACK)

      pygame.draw.rect(
          screen, (30, 30, 45), (panel_x, panel_y, panel_w, panel_h), border_radius=12
      )
      pygame.draw.rect(
          screen, WHITE, (panel_x, panel_y, panel_w, panel_h), 2, border_radius=12
      )

      title_surf = font_large.render("ARMORY SHOP", True, WHITE)
      screen.blit(
          title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, panel_y + 15)
      )

      cash_surf = font_med.render(f"Cash: ${player.cash}", True, GOLD_COLOR)
      screen.blit(cash_surf, (panel_x + 25, panel_y + 70))

      w_label = font_small.render("WEAPONS (Select One):", True, (180, 180, 200))
      screen.blit(w_label, (panel_x + 25, panel_y + 92))

      a_label = font_small.render("ARMOR UPGRADES:", True, (180, 180, 200))
      screen.blit(a_label, (panel_x + 25, panel_y + 325))

      for rect, w_name in [
          (btn_shotgun, "Shotgun"),
          (btn_ar, "Assault Rifle"),
          (btn_dmr, "DMR"),
      ]:
        w_obj = WEAPONS[w_name]
        owned_tag = (
            " [EQUIPPED]"
            if player.weapon and player.weapon.name == w_name
            else f" (${w_obj.cost})"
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

      is_ready_hover = btn_ready.collidepoint(mouse_pos)
      ready_enabled = player.weapon is not None
      draw_button(
          surface=screen,
          text="START BATTLE",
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
        enemy.weapon = random.choice(list(WEAPONS.values()))
        enemy.ammo = enemy.weapon.mag_size
        enemy_armor_choice = random.choice([
            ("None", 0, 0),
            ("Light Armor", 25, 10),
            ("Medium Armor", 50, 25),
            ("Heavy Armor", 100, 75),
        ])
        enemy.armor_name = enemy_armor_choice[0]
        enemy.armor_bonus = enemy_armor_choice[1]
        enemy.max_health = enemy.base_max_health + enemy.armor_bonus
        enemy.health = enemy.max_health

        obstacles, windows = create_map()
        reset_positions(player, enemy)
        game_state = "PLAYING"

    # --- PLAYING STATE LOGIC ---
    elif game_state == "PLAYING":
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
      player.angle = math.atan2(mouse_pos[1] - player.y, mouse_pos[0] - player.x)

      if player.is_reloading:
        player.reload_timer -= 1
        if player.reload_timer <= 0:
          player.ammo = player.weapon.mag_size
          player.is_reloading = False

      can_shoot = False
      if not player.is_reloading and player.ammo > 0:
        if player.weapon.is_auto:
          if left_click:
            can_shoot = True
        else:
          if left_click and not mouse_previously_pressed:
            can_shoot = True

      if (
          player.ammo <= 0
          and not player.is_reloading
          and left_click
          and not mouse_previously_pressed
      ):
        player.is_reloading = True
        player.reload_timer = 55

      if can_shoot and player.shoot_cooldown == 0:
        for i in range(player.weapon.pellet_count):
          offset_angle = player.angle
          if player.weapon.pellet_count > 1:
            spread_step = player.weapon.spread / (
                player.weapon.pellet_count - 1
            )
            offset_angle = (
                player.angle - (player.weapon.spread / 2) + (i * spread_step)
            )

          bx = player.x + math.cos(offset_angle) * 26
          by = player.y + math.sin(offset_angle) * 26
          bullets.append(
              Bullet(
                  bx,
                  by,
                  offset_angle,
                  speed=11,
                  damage=player.weapon.damage,
                  is_player_bullet=True,
              )
          )
        player.ammo -= 1
        player.shoot_cooldown = player.weapon.fire_rate

      if player.shoot_cooldown > 0:
        player.shoot_cooldown -= 1

      # --- Tactical Cover, Peeking & AI Reload Logic ---
      ideal_distance = 380
      dist_to_player = math.hypot(player.x - enemy.x, player.y - enemy.y)

      edx, edy = 0, 0
      if dist_to_player < ideal_distance - 40:
        edy = -0.7
      elif dist_to_player > ideal_distance + 40:
        edy = 0.7

      if enemy.ai_strafe_timer <= 0:
        enemy.ai_strafe_dir = random.choice([-1, 1])
        enemy.ai_strafe_timer = random.randint(60, 120)
      else:
        enemy.ai_strafe_timer -= 1

      edx = enemy.ai_strafe_dir * 0.8

      enemy.move(edx, edy, obstacles, windows)
      enemy.angle = math.atan2(player.y - enemy.y, player.x - enemy.x)

      # Handle AI reloading
      if enemy.is_reloading:
        enemy.reload_timer -= 1
        if enemy.reload_timer <= 0:
          enemy.ammo = enemy.weapon.mag_size
          enemy.is_reloading = False

      if enemy.ammo <= 0 and not enemy.is_reloading:
        enemy.is_reloading = True
        enemy.reload_timer = 55

      if (
          not enemy.is_reloading
          and enemy.ammo > 0
          and enemy.shoot_cooldown == 0
      ):
        for i in range(enemy.weapon.pellet_count):
          offset_angle = enemy.angle
          if enemy.weapon.pellet_count > 1:
            spread_step = enemy.weapon.spread / (
                enemy.weapon.pellet_count - 1
            )
            offset_angle = (
                enemy.angle - (enemy.weapon.spread / 2) + (i * spread_step)
            )

          bx = enemy.x + math.cos(offset_angle) * 26
          by = enemy.y + math.sin(offset_angle) * 26
          bullets.append(
              Bullet(
                  bx,
                  by,
                  offset_angle,
                  speed=9,
                  damage=enemy.weapon.damage,
                  is_player_bullet=False,
              )
          )
        enemy.ammo -= 1
        enemy.shoot_cooldown = enemy.weapon.fire_rate + random.randint(10, 25)
      elif enemy.shoot_cooldown > 0:
        enemy.shoot_cooldown -= 1

      # --- Update Bullets & Collisions ---
      for bullet in bullets[:]:
        bullet.update(obstacles, windows)
        if not bullet.active:
          bullets.remove(bullet)
          continue

        if not bullet.is_player_bullet:
          dist_p = math.hypot(bullet.x - player.x, bullet.y - player.y)
          if dist_p < player.radius + bullet.radius:
            player.health -= bullet.damage
            bullets.remove(bullet)

            if player.health <= 0:
              player.lives -= 1
              if player.lives > 0:
                player.health = player.max_health
                player.ammo = player.weapon.mag_size
                player.is_reloading = False
                reset_positions(player, enemy)
              else:
                game_state = "GAMEOVER"
                winner_text = "COMPUTER WINS!"
            break

        if bullet.is_player_bullet:
          dist_e = math.hypot(bullet.x - enemy.x, bullet.y - enemy.y)
          if dist_e < enemy.radius + bullet.radius:
            enemy.health -= bullet.damage
            bullets.remove(bullet)

            if enemy.health <= 0:
              enemy.lives -= 1
              if enemy.lives > 0:
                enemy.health = enemy.max_health
                enemy.ammo = enemy.weapon.mag_size
                reset_positions(player, enemy)
              else:
                game_state = "GAMEOVER"
                winner_text = "YOU WIN!"
            break

      # --- Render Game Graphics ---
      screen.fill(BLACK)

      for win in windows:
        win.draw(screen)

      for obs in obstacles:
        pygame.draw.rect(screen, OBSTACLE_COLOR, obs, border_radius=4)
        pygame.draw.rect(screen, WHITE, obs, 2, border_radius=4)

      player.draw(screen)
      enemy.draw(screen)

      for bullet in bullets:
        bullet.draw(screen)

      # UI Panel Top Bar
      pygame.draw.rect(screen, UI_BG, (0, 0, SCREEN_WIDTH, 70))
      pygame.draw.line(screen, WHITE, (0, 70), (SCREEN_WIDTH, 70), 2)

      # Player UI info
      draw_health_bar(
          screen,
          20,
          35,
          180,
          20,
          player.health,
          player.max_health,
          f"Player ({player.weapon.name})",
      )

      p_ammo_text = (
          f"AMMO: {player.ammo}/{player.weapon.mag_size}"
          if not player.is_reloading
          else "RELOADING..."
      )
      p_ammo_color = RELOAD_COLOR if player.is_reloading else WHITE
      p_ammo_surf = font_small.render(p_ammo_text, True, p_ammo_color)
      screen.blit(p_ammo_surf, (210, 30))

      p_lives_str = "LIVES: " + "❤️ " * player.lives
      p_surf = font_small.render(p_lives_str, True, PLAYER_COLOR)
      screen.blit(p_surf, (210, 50))

      # AI UI info
      draw_health_bar(
          screen,
          SCREEN_WIDTH - 220,
          35,
          180,
          20,
          enemy.health,
          enemy.max_health,
          f"AI ({enemy.weapon.name})",
      )

      e_ammo_text = (
          f"AMMO: {enemy.ammo}/{enemy.weapon.mag_size}"
          if not enemy.is_reloading
          else "RELOADING..."
      )
      e_ammo_color = RELOAD_COLOR if enemy.is_reloading else WHITE
      e_ammo_surf = font_small.render(e_ammo_text, True, e_ammo_color)
      screen.blit(e_ammo_surf, (SCREEN_WIDTH - 415, 30))

      e_lives_str = "LIVES: " + "❤️ " * enemy.lives
      e_surf = font_small.render(e_lives_str, True, ENEMY_COLOR)
      screen.blit(e_surf, (SCREEN_WIDTH - 415, 50))

    # --- GAME OVER STATE LOGIC ---
    elif game_state == "GAMEOVER":
      overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
      overlay.fill((0, 0, 0, 190))
      screen.blit(overlay, (0, 0))

      win_surf = font_large.render(winner_text, True, WHITE)
      screen.blit(
          win_surf,
          (
              SCREEN_WIDTH // 2 - win_surf.get_width() // 2,
              SCREEN_HEIGHT // 2 - 60,
          ),
      )

      restart_surf = font_med.render(
          "Press 'R' to Return to Armory Shop", True, (200, 200, 200)
      )
      screen.blit(
          restart_surf,
          (
              SCREEN_WIDTH // 2 - restart_surf.get_width() // 2,
              SCREEN_HEIGHT // 2 + 15,
          ),
      )

    mouse_previously_pressed = left_click
    pygame.display.flip()
    clock.tick(FPS)


if __name__ == "__main__":
  main()