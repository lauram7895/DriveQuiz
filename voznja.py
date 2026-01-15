import pygame
import sys
import random
import subprocess

# Inicijalizacija Pygamea
pygame.init()

# Dimenzije prozora
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DriveTest")

# Boje
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
YELLOW = (255, 255, 0)

# Font
FONT = pygame.font.SysFont(None, 48)
SMALL_FONT = pygame.font.SysFont(None, 36)

# Stanja igre
START_SCREEN = 0
DRIVE_SCREEN = 1
GAME_OVER_SCREEN = 2
CHOICE_SCREEN = 3  # Ekran za izbor između vožnje i parkiranja
state = START_SCREEN

# Učitavanje slike auta
player_car = pygame.image.load("auto1.png")
player_car = pygame.transform.scale(player_car, (80, 100))

# Učitavanje slike neprijateljskog auta
enemy_car_img = pygame.image.load("auto2.png")
enemy_car_img = pygame.transform.scale(enemy_car_img, (80, 100))

# Pozicija auta
player_x = WIDTH // 2 - 30
player_y = HEIGHT - 140

# Cesta
road_width = 400
road_x = (WIDTH - road_width) // 2

# Brzina
clock = pygame.time.Clock()
player_speed = 5
road_speed = 5

# Bodovi
score = 0
coins = []
enemy_cars = []


# Funkcije
def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect(center=(x, y))
    surface.blit(textobj, textrect)


def spawn_coin():
    coin_x = random.randint(road_x + 10, road_x + road_width - 10)
    coin_y = -10
    coins.append([coin_x, coin_y])


def spawn_enemy_car():
    enemy_x = random.randint(road_x, road_x + road_width - 60)
    enemy_y = -120
    enemy_cars.append([enemy_x, enemy_y])


def restart_quiz():
    """Pokreće kviz.py i zatvara trenutnu igru."""
    subprocess.call([sys.executable, "kviz.py"])
    pygame.quit()
    sys.exit()


# Glavna petlja
running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if state == START_SCREEN and event.type == pygame.MOUSEBUTTONDOWN:
            state = DRIVE_SCREEN
            player_x = WIDTH // 2 - 30  # Resetiraj auto na početnu poziciju
            score = 0
            enemy_cars = []
            coins = []

        elif state == GAME_OVER_SCREEN and event.type == pygame.MOUSEBUTTONDOWN:
            retry_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 50)
            if retry_button.collidepoint(event.pos):
                restart_quiz()  # Pokreće kviz.py nakon sudara

        elif state == CHOICE_SCREEN and event.type == pygame.MOUSEBUTTONDOWN:
            if drive_button.collidepoint(event.pos):
                subprocess.call([sys.executable, "voznja.py"])
                pygame.quit()
                sys.exit()
            elif park_button.collidepoint(event.pos):
                subprocess.call([sys.executable, "parking.py"])
                pygame.quit()
                sys.exit()

    if state == START_SCREEN:
        draw_text("Ispit vožnje", FONT, BLACK, screen, WIDTH // 2, HEIGHT // 3)
        start_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2, 200, 50)
        pygame.draw.rect(screen, GRAY, start_button)
        draw_text("Početak vožnje", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 25)

    elif state == DRIVE_SCREEN:
        screen.fill(GREEN)
        pygame.draw.rect(screen, GRAY, (road_x, 0, road_width, HEIGHT))
        pygame.draw.line(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 5)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > road_x:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < road_x + road_width - 60:
            player_x += player_speed

        if random.randint(0, 100) < 2:
            spawn_coin()

        if random.randint(0, 100) < 1:
            spawn_enemy_car()

        for coin in coins[:]:
            coin[1] += road_speed
            pygame.draw.circle(screen, YELLOW, (coin[0], coin[1]), 10)
            if (player_x < coin[0] < player_x + 60) and (player_y < coin[1] < player_y + 100):
                coins.remove(coin)
                score += 1

                # Ako igrač sakupi 5 bodova, prebacuje se na ekran s izborom vožnje ili parkiranja
                if score >= 5:
                    state = CHOICE_SCREEN

        for enemy in enemy_cars[:]:
            enemy[1] += road_speed
            screen.blit(enemy_car_img, (enemy[0], enemy[1]))

            # Provjera sudara
            if (player_x < enemy[0] + 60 and player_x + 60 > enemy[0] and
                    player_y < enemy[1] + 100 and player_y + 100 > enemy[1]):
                state = GAME_OVER_SCREEN

            if enemy[1] > HEIGHT:
                enemy_cars.remove(enemy)

        screen.blit(player_car, (player_x, player_y))
        draw_text(f"Bodovi: {score}", SMALL_FONT, BLACK, screen, 100, 50)

    elif state == GAME_OVER_SCREEN:
        screen.fill(WHITE)
        draw_text("Sudar! Ispit nije položen!", FONT, RED, screen, WIDTH // 2, HEIGHT // 3)

        retry_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 50)
        pygame.draw.rect(screen, GRAY, retry_button)
        draw_text("Pokušaj ponovo", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 75)

    elif state == CHOICE_SCREEN:  # Novi ekran za odabir između vožnje i parkiranja
        screen.fill(WHITE)
        draw_text("Odaberi nastavak:", FONT, BLACK, screen, WIDTH // 2, HEIGHT // 3)

        drive_button = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2, 300, 50)
        pygame.draw.rect(screen, WHITE, drive_button)
        draw_text("VOŽNJA", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 25)

        park_button = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 70, 300, 50)
        pygame.draw.rect(screen, WHITE, park_button)
        draw_text("PARKIRANJE", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 95)

    pygame.display.flip()
    clock.tick(60)
