import pygame
import random

pygame.init()

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Enemys and Player")

running = True
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 48)

# Colors
RED = (255, 0, 0)
PURPLE = (255, 0, 255)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (150, 150, 150)

# Player setup
player_size = 50
player = pygame.Rect(
    SCREEN_WIDTH // 2 - player_size // 2,
    SCREEN_HEIGHT - player_size - 20,
    player_size,
    player_size,
)
player_speed = 6

# Enemy setup
enemy_size = 40
enemy_speed = 4
enemies = []
SPAWN_EVENT = pygame.USEREVENT + 2
pygame.time.set_timer(SPAWN_EVENT, 1200)

# Countdown timer setup
time_left = 30
COUNTDOWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(COUNTDOWN_EVENT, 1000)

score = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == COUNTDOWN_EVENT:
            if time_left > 0:
                time_left -= 1
            else:
                running = False
        elif event.type == SPAWN_EVENT:
            x_pos = random.randint(0, SCREEN_WIDTH - enemy_size)
            enemies.append(pygame.Rect(x_pos, -enemy_size, enemy_size, enemy_size))

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player.y -= player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player.y += player_speed

    # Keep player inside screen bounds
    player.clamp_ip(screen.get_rect())

    # Update enemies and check collisions
    for enemy in enemies[:]:
        enemy.y += enemy_speed
        if enemy.colliderect(player):
            running = False
        elif enemy.top > SCREEN_HEIGHT:
            enemies.remove(enemy)
            score += 1

    # Draw everything
    screen.fill(BLACK)
    pygame.draw.rect(screen, CYAN, player)

    for enemy in enemies:
        pygame.draw.rect(screen, RED, enemy)

    timer_text = font.render(f"Time: {time_left}", True, WHITE)
    score_text = font.render(f"Score: {score}", True, YELLOW)
    screen.blit(timer_text, (20, 20))
    screen.blit(score_text, (20, 70))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()