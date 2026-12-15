import pygame
import random

pygame.init()

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 1000

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Enemys and Player")

running = True
clock = pygame.time.Clock()

# Colors
RED = (255, 0, 0)
PURPLE = (255, 0, 255)
BLUE = (0, 0, 255)
CYAN = (0, 255, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (150, 150, 150)
BROWN = (137, 81, 42)

vel_y = 0
gravity = 0.8
jump_strength = -17.5
on_ground = False

ground = pygame.Rect(0, 820, 20000, 1000)
grass = pygame.Rect(0, 820, 20000, 40)
floor_y = ground.top

player_width = 20
player_height = 40
player_x = 100
player_y = floor_y - player_height
speed = 15

try:
    player_img = pygame.image.load("imagess.jpeg").convert_alpha()
    player_img = pygame.transform.scale(player_img, (player_width, player_height))
except pygame.error:
    player_img = None

time = 100
COUNTDOWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(COUNTDOWN_EVENT, 1000)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == COUNTDOWN_EVENT:
            if time > 0:
                time -= 1
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and on_ground:
                vel_y = jump_strength
                on_ground = False

    keys = pygame.key.get_pressed()

    """
    ================================
    Player movements and boundaries
    ================================
    """
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x -= speed
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x += speed

    if player_x < 0:
        player_x = 0
    if player_x > SCREEN_WIDTH - player_width:
        player_x = SCREEN_WIDTH - player_width

    # Gravity & vertical movement
    vel_y += gravity
    player_y += vel_y

    if player_y < 0:
        player_y = 0
        vel_y = 0

    # Floor collision using bottom of player sprite
    player_bottom = player_y + player_height
    if player_bottom >= floor_y:
        player_y = floor_y - player_height
        vel_y = 0
        on_ground = True
    else:
        on_ground = False

    screen.fill((20, 20, 40))

    if player_img:
        screen.blit(player_img, (player_x, player_y))
    else:
        pygame.draw.rect(screen, GREEN, (player_x, player_y, player_width, player_height))

    pygame.draw.rect(screen, BROWN, ground)
    pygame.draw.rect(screen, GREEN, grass)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()