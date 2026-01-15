import pygame
import random
import sys
import subprocess

pygame.init()

# Postavke ekrana
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Parking Game")

# Učitavanje slika
auto_img = pygame.image.load("auto1.png")
auto_img = pygame.transform.scale(auto_img, (80, 100))
enemy_img = pygame.image.load("auto2.png")
enemy_img = pygame.transform.scale(enemy_img, (80, 100))
person1_img = pygame.image.load("osoba1.png")
person1_img = pygame.transform.scale(person1_img, (30, 50))
person2_img = pygame.image.load("osoba2.png")
person2_img = pygame.transform.scale(person2_img, (30, 50))

# Boje
GRAY = (100, 100, 100)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Parkirna mjesta
parking_spots = [pygame.Rect(100 + i * 100, 150, 60, 120) for i in range(6)] + [pygame.Rect(100 + i * 100, 350, 60, 120)
                                                                                for i in range(6)]

# Odabir nasumičnog ciljanog mjesta i neprijateljskih auta
target_spot = random.choice(parking_spots)
enemy_spots = random.sample([spot for spot in parking_spots if spot != target_spot], 7)

# Nasumično postavljanje osoba
num_persons = 5
persons = []
for _ in range(num_persons):
    while True:
        x = random.randint(100, 700)
        y = random.randint(100, 500)
        person_rect = pygame.Rect(x, y, 30, 50)
        if not any(person_rect.colliderect(enemy) for enemy in enemy_spots):
            persons.append({'x': x, 'y': y, 'dx': random.choice([-1, 1]) * 0.5, 'dy': random.choice([-1, 1]) * 0.5,
                            'img': random.choice([person1_img, person2_img])})
            break

# Auto igrača
car_x, car_y = 50, HEIGHT - 150
car_speed = 5
car_angle = 0

font = pygame.font.Font(None, 50)
clock = pygame.time.Clock()

# Funkcije
def show_end_screen(message, buttons):
    screen.fill(WHITE)
    text = font.render(message, True, BLACK)
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 3))

    button_font = pygame.font.Font(None, 40)  # Smanjen font za gumbe
    button_rects = []

    for i, (btn_text, action) in enumerate(buttons):
        btn_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + i * 70, 200, 50)
        button_rects.append((btn_rect, action))
        pygame.draw.rect(screen, WHITE, btn_rect)

        # Renderiraj tekst i centriraj ga unutar gumba
        btn_label = button_font.render(btn_text, True, BLACK)
        btn_text_x = btn_rect.x + (btn_rect.width - btn_label.get_width()) // 2
        btn_text_y = btn_rect.y + (btn_rect.height - btn_label.get_height()) // 2
        screen.blit(btn_label, (btn_text_x, btn_text_y))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for btn_rect, action in button_rects:
                    if btn_rect.collidepoint(event.pos):
                        action()


def start_voznja():
    subprocess.call([sys.executable, "voznja.py"])
    pygame.quit()
    sys.exit()


def restart_parking():
    subprocess.call([sys.executable, "parking.py"])
    pygame.quit()
    sys.exit()


def restart_quiz():
    subprocess.call([sys.executable, "kviz.py"])
    pygame.quit()
    sys.exit()


running = True
while running:
    screen.fill(GRAY)

    for spot in parking_spots:
        pygame.draw.rect(screen, WHITE, spot, 2)
    pygame.draw.rect(screen, GREEN, target_spot)

    for enemy in enemy_spots:
        screen.blit(enemy_img, (enemy.x, enemy.y))

    for person in persons:
        person['x'] += person['dx']
        person['y'] += person['dy']
        if not (0 <= person['x'] <= WIDTH - 30 and 0 <= person['y'] <= HEIGHT - 50):
            person['dx'] *= -1
            person['dy'] *= -1
        screen.blit(person['img'], (person['x'], person['y']))

    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        car_y -= car_speed if car_angle == 0 else 0
        car_x += car_speed if car_angle == 90 else 0
        car_y += car_speed if car_angle == 180 else 0
        car_x -= car_speed if car_angle == 270 else 0
    if keys[pygame.K_DOWN]:
        car_y += car_speed if car_angle == 0 else 0
        car_x -= car_speed if car_angle == 90 else 0
        car_y -= car_speed if car_angle == 180 else 0
        car_x += car_speed if car_angle == 270 else 0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                car_angle = (car_angle - 90) % 360
            elif event.key == pygame.K_RIGHT:
                car_angle = (car_angle + 90) % 360

    rotated_car = pygame.transform.rotate(auto_img, -car_angle)
    rect = rotated_car.get_rect(center=(car_x + 25, car_y + 50))
    screen.blit(rotated_car, rect.topleft)

    # Provjera parkiranja (cijeli auto mora biti unutar ciljanog mjesta)
    car_rect = pygame.Rect(car_x, car_y, 50, 100)
    if target_spot.contains(car_rect):
        show_end_screen("Parkiranje uspješno! Odaberi nastavak:", [("VOŽNJA", start_voznja), ("PARKIRANJE", restart_parking)])

    # Preciznija detekcija sudara (smanjeni sudarni okviri)
    collision_rect = pygame.Rect(car_x + 10, car_y + 10, 30, 80)  # Manji sudarni okvir auta
    enemy_collision = any(collision_rect.colliderect(pygame.Rect(enemy.x + 10, enemy.y + 10, 30, 80)) for enemy in enemy_spots)
    person_collision = any(collision_rect.colliderect(pygame.Rect(person['x'] + 5, person['y'] + 5, 20, 40)) for person in persons)

    if enemy_collision or person_collision:
        show_end_screen("Sudar! Ispit nije položen!", [("Pokušaj ponovo", restart_quiz)])

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
