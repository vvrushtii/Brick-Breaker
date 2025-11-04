import pygame
import sys
import os

pygame.init()
pygame.mixer.init()

# -------------------- ASSETS --------------------
ASSETS = {
    "background": r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\background.jpg",
    "ball":       r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\ball.png",
    "brick":      r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\brick.jpg",
    "paddle":     r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\paddle.jpg",
    "music":      r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\background_music.mp3",
    "bounce":     r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\bounce.mp3",
    "brick_hit":  r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\brick_hit.mp3",
    "game_over":  r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\game_over.mp3",
}

# -------------------- CONFIG --------------------
WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 230, 100)
LIGHT_BLUE = (173, 216, 255)
DARK_BLUE = (10, 20, 50)
GRAY = (40, 40, 40)
RED = (220, 80, 80)
GREEN = (80, 220, 120)
ORANGE = (255, 165, 80)

# -------------------- SETUP --------------------
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Brick Breaker")
clock = pygame.time.Clock()

# Try loading custom arcade font if available
FONT_PATH = r"C:\Users\vrush\OneDrive\Documents\Desktop\BrickBreaker\assets\ArcadeClassic.ttf"
if os.path.exists(FONT_PATH):
    big_font = pygame.font.Font(FONT_PATH, 64)
    button_font = pygame.font.Font(FONT_PATH, 36)
    menu_font = pygame.font.Font(FONT_PATH, 22)
    small_font = pygame.font.Font(FONT_PATH, 18)
else:
    big_font = pygame.font.SysFont("arial", 64, bold=True)
    button_font = pygame.font.SysFont("arial", 36, bold=True)
    menu_font = pygame.font.SysFont("arial", 22)
    small_font = pygame.font.SysFont("arial", 18)

# -------------------- LOAD ASSETS --------------------
def load_image(path, size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img
    except:
        return None

def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

bg_img = load_image(ASSETS["background"], (WIDTH, HEIGHT))
brick_img = load_image(ASSETS["brick"], (80, 30))
paddle_img = load_image(ASSETS["paddle"], (120, 18))
ball_img = load_image(ASSETS["ball"], (16, 16))

sound_bounce = load_sound(ASSETS["bounce"])
sound_brick = load_sound(ASSETS["brick_hit"])
sound_game_over = load_sound(ASSETS["game_over"])

try:
    pygame.mixer.music.load(ASSETS["music"])
    MUSIC_AVAILABLE = True
except:
    MUSIC_AVAILABLE = False

# -------------------- CLASSES --------------------
class Paddle:
    def __init__(self, speed=8):
        self.rect = pygame.Rect(WIDTH//2 - 60, HEIGHT - 40, 120, 18)
        self.speed = speed
    def move(self, dx):
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x + dx))
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.move(-self.speed)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.move(self.speed)
    def draw(self, surf):
        if paddle_img:
            surf.blit(paddle_img, self.rect)
        else:
            pygame.draw.rect(surf, LIGHT_BLUE, self.rect)

class Ball:
    def __init__(self, speed=4):
        self.rect = pygame.Rect(WIDTH//2, HEIGHT//2, 16, 16)
        self.base_speed = speed
        self.speed_x = speed
        self.speed_y = -speed
        self.in_play = False
    def reset(self, paddle_rect):
        self.rect.centerx = paddle_rect.centerx
        self.rect.bottom = paddle_rect.top - 4
        self.in_play = False
        self.speed_x = self.base_speed
        self.speed_y = -self.base_speed
    def launch(self):
        self.in_play = True
    def update(self, paddle_rect, bricks):
        if not self.in_play:
            self.rect.centerx = paddle_rect.centerx
            self.rect.bottom = paddle_rect.top - 4
            return None
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.speed_x *= -1
            if sound_bounce: sound_bounce.play()
        if self.rect.top <= 0:
            self.speed_y *= -1
            if sound_bounce: sound_bounce.play()
        if self.rect.colliderect(paddle_rect):
            self.speed_y *= -1
            if sound_bounce: sound_bounce.play()
        for i, b in enumerate(bricks):
            if self.rect.colliderect(b):
                self.speed_y *= -1
                if sound_brick: sound_brick.play()
                return i
        return None
    def draw(self, surf):
        if ball_img:
            surf.blit(ball_img, self.rect)
        else:
            pygame.draw.ellipse(surf, WHITE, self.rect)

# -------------------- HELPERS --------------------
def create_bricks(level):
    bricks = []
    start_x = (WIDTH - (8 * (80 + 6))) // 2
    colors = [LIGHT_BLUE, ORANGE, GREEN, RED]
    color = colors[level % len(colors)]
    for r in range(5 + level):  # slightly more rows each level
        for c in range(8):
            x = start_x + c * (80 + 6)
            y = 60 + r * (30 + 6)
            bricks.append((pygame.Rect(x, y, 80, 30), color))
    return bricks

def draw_bricks(surf, bricks):
    for b, color in bricks:
        if brick_img:
            surf.blit(brick_img, b)
        else:
            pygame.draw.rect(surf, color, b)

def draw_text_center(surf, text, y, font_, color):
    txt = font_.render(text, True, color)
    rect = txt.get_rect(center=(WIDTH//2, y))
    surf.blit(txt, rect)

# -------------------- MAIN MENU --------------------
def main_menu():
    button_rect = pygame.Rect(WIDTH//2 - 150, 240, 300, 70)
    instructions = [
        "Use LEFT and RIGHT arrow keys (or A/D) to move the paddle.",
        "Press SPACEBAR to launch the ball once the game starts.",
        "Break all the bricks to move to the next level.",
        "Press Q anytime to quit the game."
    ]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    return "start"
                if event.key == pygame.K_q:
                    return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    return "start"

        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill(DARK_BLUE)

        draw_text_center(screen, "BRICK BREAKER", 110, big_font, YELLOW)

        pygame.draw.rect(screen, (255, 215, 0), button_rect, border_radius=12)
        pygame.draw.rect(screen, WHITE, button_rect, 3, border_radius=12)
        text = button_font.render("START GAME", True, BLACK)
        text_rect = text.get_rect(center=button_rect.center)
        screen.blit(text, text_rect)

        start_y = 340
        box_w, box_h, gap = 650, 55, 10
        for i, text in enumerate(instructions):
            y = start_y + i * (box_h + gap)
            pygame.draw.rect(screen, GRAY, (WIDTH//2 - box_w//2, y, box_w, box_h), border_radius=10)
            pygame.draw.rect(screen, WHITE, (WIDTH//2 - box_w//2, y, box_w, box_h), 2, border_radius=10)
            wrapped = small_font.render(text, True, LIGHT_BLUE)
            rect = wrapped.get_rect(center=(WIDTH//2, y + box_h//2))
            screen.blit(wrapped, rect)

        pygame.display.flip()
        clock.tick(FPS)

# -------------------- LEVEL SCREEN --------------------
def level_cleared_screen(level):
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False

        screen.fill(DARK_BLUE)
        draw_text_center(screen, f"LEVEL {level} CLEARED!", 250, big_font, YELLOW)
        draw_text_center(screen, "Press SPACE to Continue", 340, button_font, LIGHT_BLUE)
        pygame.display.flip()
        clock.tick(30)
    return True

# -------------------- GAME LOOP --------------------
def main_game():
    level = 1
    score = 0
    while True:
        paddle = Paddle(speed=7 + level * 0.5)
        ball = Ball(speed=4 + level * 0.3)
        bricks = create_bricks(level)
        game_over = False

        if MUSIC_AVAILABLE:
            pygame.mixer.music.play(-1)

        ball.reset(paddle.rect)

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        ball.launch()
                    if event.key == pygame.K_r and game_over:
                        return "restart"
                    if event.key == pygame.K_q:
                        return "quit"

            if not game_over:
                paddle.update()
                hit = ball.update(paddle.rect, [b for b, _ in bricks])
                if hit is not None:
                    del bricks[hit]
                    score += 10
                if ball.rect.top > HEIGHT:
                    game_over = True
                    pygame.mixer.stop()
                    if sound_game_over: sound_game_over.play()
                if not bricks:
                    pygame.mixer.stop()
                    if not level_cleared_screen(level):
                        return "quit"
                    level += 1
                    break

            if bg_img:
                screen.blit(bg_img, (0, 0))
            else:
                screen.fill(DARK_BLUE)

            draw_bricks(screen, bricks)
            paddle.draw(screen)
            ball.draw(screen)

            # Score + Level Box
            info_box = pygame.Rect(10, 10, 240, 40)
            pygame.draw.rect(screen, (25, 25, 25), info_box, border_radius=10)
            pygame.draw.rect(screen, WHITE, info_box, 2, border_radius=10)
            text = menu_font.render(f"SCORE: {score}   LEVEL: {level}", True, YELLOW)
            screen.blit(text, (info_box.x + 15, info_box.y + 8))

            if game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, (0, 0))
                lines = ["GAME OVER", f"Final Score: {score}", "Press R to Restart", "Press Q to Quit"]
                box_w, box_h = 560, 200
                x, y = (WIDTH - box_w)//2, (HEIGHT - box_h)//2
                pygame.draw.rect(screen, GRAY, (x, y, box_w, box_h), border_radius=12)
                pygame.draw.rect(screen, WHITE, (x, y, box_w, box_h), 3, border_radius=12)
                for i, line in enumerate(lines):
                    t = button_font.render(line, True, YELLOW)
                    tr = t.get_rect(center=(WIDTH//2, y + 50 + i*40))
                    screen.blit(t, tr)

            pygame.display.flip()
            clock.tick(FPS)

# -------------------- MAIN --------------------
def main():
    while True:
        menu = main_menu()
        if menu == "quit":
            break
        if menu == "start":
            result = main_game()
            if result == "quit":
                break
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()