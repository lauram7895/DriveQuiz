import pygame
import sys
import subprocess
import random

# Inicijalizacija Pygamea
pygame.init()

# Dimenzije prozora
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DriveQuiz")

# Boje
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)

# Font
FONT = pygame.font.SysFont(None, 48)
SMALL_FONT = pygame.font.SysFont(None, 36)

# Sva pitanja (10 ukupno)
all_questions = [
    {"question": "Koje boje je znak stop?", "options": ["Plava", "Crvena", "Zelena"], "answer": 1},
    {"question": "Koliko iznosi ograničenje brzine u naselju?", "options": ["50 km/h", "80 km/h", "100 km/h"],
     "answer": 0},
    {"question": "Koje svjetlo koristimo po magli?", "options": ["Duga svjetla", "Pozicijska svjetla", "Maglenke"],
     "answer": 2},
    {"question": "Što znači treptavo žuto svjetlo na semaforu?",
     "options": ["Zabrana prolaza", "Opasnost, povećaj oprez", "Slobodan prolaz"], "answer": 1},
    {"question": "Koje dokumente morate imati uz sebe tijekom vožnje?",
     "options": ["Osobnu iskaznicu", "Vozačku dozvolu i prometnu dozvolu", "Samo prometnu dozvolu"], "answer": 1},
    {"question": "Kada smijete pretjecati vozilo s desne strane?",
     "options": ["Nikada", "Kad je gustoća prometa velika", "Na cestama s više traka u istom smjeru"], "answer": 2},
    {"question": "Što znači puni bijeli krug na prometnom znaku?",
     "options": ["Zabrana prometovanja", "Ograničenje brzine", "Obavezno zaustavljanje"], "answer": 0},
    {"question": "Koliki je minimalni profil gazećeg sloja na ljetnim gumama?", "options": ["1.6 mm", "3 mm", "5 mm"],
     "answer": 0},
    {"question": "Kada je obavezno koristiti dnevna ili kratka svjetla?",
     "options": ["Samo noću", "Uvijek tijekom vožnje", "Samo kad pada kiša"], "answer": 1},
    {"question": "Što trebate učiniti ako vam pukne guma tijekom vožnje?",
     "options": ["Naglo zakočiti", "Postupno smanjiti brzinu i sigurno se zaustaviti",
                 "Nastaviti voziti do prve benzinske postaje"], "answer": 1},
]

# Stanja igre
START_SCREEN = 0
QUIZ_SCREEN = 1
RESULT_SCREEN = 2
CHOICE_SCREEN = 3
state = START_SCREEN

# Globalne varijable
current_question = 0
score = 0
text_colors = [BLACK] * 3
questions = []


# Funkcija za biranje 5 slučajnih pitanja
def get_random_questions():
    return random.sample(all_questions, 5)


# Funkcija za crtanje teksta
def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect(center=(x, y))
    surface.blit(textobj, textrect)


running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if state == START_SCREEN:
            if event.type == pygame.MOUSEBUTTONDOWN and start_button.collidepoint(event.pos):
                state = QUIZ_SCREEN
                current_question, score = 0, 0
                text_colors = [BLACK] * 3
                questions = get_random_questions()


        elif state == QUIZ_SCREEN:
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i, btn in enumerate(option_buttons):
                    if btn.collidepoint(event.pos):
                        if i == questions[current_question]["answer"]:
                            score += 1
                            text_colors[i] = GREEN

                        else:
                            text_colors[i] = RED

                        screen.fill(WHITE)
                        q = questions[current_question]
                        draw_text(q["question"], SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 4)

                        for j, option in enumerate(q["options"]):
                            btn = option_buttons[j]
                            #pygame.draw.rect(screen, GRAY, btn)
                            draw_text(option, SMALL_FONT, text_colors[j], screen, WIDTH // 2, HEIGHT // 2 + j * 70 + 25)

                        draw_text(f"Bodovi: {score}", SMALL_FONT, BLACK, screen, WIDTH - 100, 50)
                        pygame.display.flip()

                        pygame.time.delay(1000)

                        current_question += 1

                        if current_question >= len(questions):
                            if score == len(questions):
                                state = CHOICE_SCREEN  # Ako su svi odgovori točni, prelazimo na odabir vožnje ili parkiranja

                            else:
                                state = RESULT_SCREEN  # Inače, rezultat se prikazuje


                        else:

                            text_colors = [BLACK] * 3

        elif state == RESULT_SCREEN:
            if event.type == pygame.MOUSEBUTTONDOWN and retry_button.collidepoint(event.pos):
                state = START_SCREEN

        elif state == CHOICE_SCREEN:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if drive_button.collidepoint(event.pos):
                    pygame.quit()
                    subprocess.call([sys.executable, "voznja.py"])
                    sys.exit()
                elif park_button.collidepoint(event.pos):
                    pygame.quit()
                    subprocess.call([sys.executable, "parking.py"])
                    sys.exit()

    if state == START_SCREEN:
        draw_text("DriveQuiz", FONT, BLACK, screen, WIDTH // 2, HEIGHT // 3)
        start_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2, 200, 50)
        pygame.draw.rect(screen, GRAY, start_button)
        draw_text("Početak ispita", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 25)

    elif state == QUIZ_SCREEN:
        if current_question < len(questions):
            q = questions[current_question]
            draw_text(q["question"], SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 4)
            option_buttons = []

            for i, option in enumerate(q["options"]):
                btn = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + i * 70, 300, 50)
                option_buttons.append(btn)
                #pygame.draw.rect(screen, GRAY, btn)
                draw_text(option, SMALL_FONT, text_colors[i], screen, WIDTH // 2, HEIGHT // 2 + i * 70 + 25)

            draw_text(f"Bodovi: {score}", SMALL_FONT, BLACK, screen, WIDTH - 100, 50)

    elif state == RESULT_SCREEN:
        draw_text("Niste položili ispit.", FONT, RED, screen, WIDTH // 2, HEIGHT // 3)
        retry_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 100, 200, 50)
        pygame.draw.rect(screen, GRAY, retry_button)
        draw_text("Pokušaj ponovo", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 125)

    elif state == CHOICE_SCREEN:
        draw_text("Položili ste ispit! Odaberite nastavak:", FONT, GREEN, screen, WIDTH // 2, HEIGHT // 4)
        drive_button = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 - 40, 300, 60)
        pygame.draw.rect(screen, GRAY, drive_button)
        draw_text("Vožnja", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 - 10)
        park_button = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 40, 300, 60)
        pygame.draw.rect(screen, GRAY, park_button)
        draw_text("Parkiranje", SMALL_FONT, BLACK, screen, WIDTH // 2, HEIGHT // 2 + 70)

    pygame.display.flip()