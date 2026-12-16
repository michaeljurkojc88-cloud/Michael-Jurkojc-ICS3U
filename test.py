import pygame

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

walls = [
    pygame.Rect(200, 600, 250, 30),
    pygame.Rect(600, 500, 250, 30),
    pygame.Rect(1000, 600, 250, 30),
]

vel_y = 0
gravity = 0.8
jump_strength = -20
on_ground = False

ground = pygame.Rect(0, 820, 20000, 1000)
grass = pygame.Rect(0, 820, 20000, 40)
floor_y = ground.top

player_width = 20
player_height = 40
speed = 15
player_rect = pygame.Rect(100, floor_y - player_height, player_width, player_height)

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
    Player movements and wall collisions
    ================================
    """
    move_x = 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        move_x -= speed
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        move_x += speed

    # 1. Move horizontally and resolve wall collisions
    player_rect.x += move_x
    if player_rect.left < 0:
        player_rect.left = 0
    if player_rect.right > SCREEN_WIDTH:
        player_rect.right = SCREEN_WIDTH

    for wall in walls:
        if player_rect.colliderect(wall):
            if move_x > 0:
                player_rect.right = wall.left
            elif move_x < 0:
                player_rect.left = wall.right

    # 2. Apply gravity, move vertically, and resolve wall/floor collisions
    on_ground = False
    vel_y += gravity
    player_rect.y += vel_y

    if player_rect.top < 0:
        player_rect.top = 0
        vel_y = 0

    for wall in walls:
        if player_rect.colliderect(wall):
            if vel_y > 0:
                player_rect.bottom = wall.top
                vel_y = 0
                on_ground = True
            elif vel_y < 0:
                player_rect.top = wall.bottom
                vel_y = 0

    if player_rect.bottom >= floor_y:
        player_rect.bottom = floor_y
        vel_y = 0
        on_ground = True

    screen.fill((20, 20, 40))

    if player_img:
        screen.blit(player_img, player_rect)
    else:
        pygame.draw.rect(screen, GREEN, player_rect)

    for wall in walls:
        pygame.draw.rect(screen, BROWN, wall)

    pygame.draw.rect(screen, BROWN, ground)
    pygame.draw.rect(screen, GREEN, grass)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()