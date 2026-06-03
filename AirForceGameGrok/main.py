import pygame
import random
import sys

# ========================= CONFIG =========================
pygame.init()
pygame.joystick.init()  # --- CONTROLLER ADDITION: Initialize Joystick subsystem ---

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Fox Python - 8-BIT Edition")
clock = pygame.time.Clock()
FPS = 60

# --- CONTROLLER ADDITION: Connect to the iBuffalo Pad ---
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"Controller Connected: {joystick.get_name()}")
else:
    print("No controller detected. Defaulting to keyboard controls.")

# 8-BIT Limited Color Palette
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (180, 0, 255)
CYAN = (0, 255, 255)
GRAY = (100, 100, 100)

# Player
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 8

# Game variables
score = 0
health = 100
game_over = False

# Lists
lasers = []
enemies = []
particles = []

font = pygame.font.SysFont("Courier", 28, bold=True)  # Retro font feel
big_font = pygame.font.SysFont("Courier", 64, bold=True)

# ========================= STARFIELD =========================
stars = []
for _ in range(150):  # Fewer stars for retro feel
    stars.append([random.randint(0, WIDTH),
                  random.randint(0, HEIGHT),
                  random.randint(1, 3)])  # Integer speeds


# ========================= CLASSES =========================
class Enemy:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.size = 28
        self.health = 2
        self.speed = 3.8

    def update(self):
        self.z -= self.speed
        scale = 380 / (self.z + 380)
        self.screen_x = self.x * scale + WIDTH // 2
        self.screen_y = HEIGHT // 2 - 80 + (self.z * 0.25)
        self.screen_size = int(self.size * scale)

    def draw(self):
        scale = 380 / (self.z + 380)
        sz = int(self.size * scale)
        sx, sy = int(self.screen_x), int(self.screen_y)

        # Simple 8-bit enemy (triangle + details)
        color = RED if scale > 0.7 else PURPLE
        # Body
        pygame.draw.polygon(screen, color, [
            (sx, sy - sz),
            (sx - sz, sy + sz),
            (sx + sz, sy + sz)
        ])
        # Cockpit
        pygame.draw.rect(screen, CYAN, (sx - 6, sy - sz // 2, 12, 10))


class Laser:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 16

    def update(self):
        self.y -= self.speed

    def draw(self):
        # Blocky 8-bit laser
        pygame.draw.rect(screen, YELLOW, (self.x - 5, self.y - 28, 10, 32))
        pygame.draw.rect(screen, WHITE, (self.x - 2, self.y - 32, 4, 36))


# ========================= FUNCTIONS =========================
def create_explosion(x, y):
    for _ in range(18):  # Fewer particles
        particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-5, 5),
            'vy': random.uniform(-5, 5),
            'life': random.randint(15, 30),
            'color': random.choice([YELLOW, RED, WHITE, CYAN])
        })


def draw_hud():
    score_text = font.render(f"SCORE {score:06d}", True, WHITE)
    health_text = font.render(f"HULL {health}%", True, GREEN if health > 30 else RED)
    screen.blit(score_text, (20, 15))
    screen.blit(health_text, (WIDTH - 180, 15))


# ========================= MAIN LOOP =========================
running = True
spawn_timer = 0

while running:
    current_time = pygame.time.get_ticks()

    # --- CONTROLLER ADDITION: Variables to hold joystick state for this frame ---
    js_left = js_right = js_up = js_down = js_shoot = js_restart = False
    if joystick:
        # iBuffalo D-Pad behaves as axes. Deadzone check included (> 0.5 or < -0.5)
        if joystick.get_axis(0) < -0.5: js_left = True
        if joystick.get_axis(0) > 0.5:  js_right = True
        if joystick.get_axis(1) < -0.5: js_up = True
        if joystick.get_axis(1) > 0.5:  js_down = True

        # iBuffalo Button Map: B=0, Y=1, Select=2, Start=3, A=4, X=5
        if joystick.get_button(0) or joystick.get_button(4):  # B or A to shoot
            js_shoot = True
        if joystick.get_button(3):  # START to restart game
            js_restart = True

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Restart via Keyboard OR Controller
        if game_over:
            if (event.type == pygame.KEYDOWN and event.key == pygame.K_r) or js_restart:
                score = 0
                health = 100
                enemies.clear()
                lasers.clear()
                particles.clear()
                game_over = False

    if game_over:
        screen.fill(BLACK)
        go_text = big_font.render("MISSION FAILED", True, RED)
        restart = font.render("PRESS R OR START TO RESTART", True, WHITE)  # Updated text
        final_score = font.render(f"FINAL SCORE {score:06d}", True, YELLOW)
        screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, 220))
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, 320))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 400))
        pygame.display.flip()
        clock.tick(30)
        continue

    # Controls (Combined Keyboard and iBuffalo Gamepad)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a] or js_left:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d] or js_right:
        player_x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w] or js_up:
        player_y -= player_speed * 0.7
    if keys[pygame.K_DOWN] or keys[pygame.K_s] or js_down:
        player_y += player_speed * 0.7

    player_x = max(80, min(WIDTH - 80, player_x))
    player_y = max(HEIGHT // 2, min(HEIGHT - 80, player_y))

    # Shooting (auto-fire handling for keys or joystick)
    if (keys[pygame.K_SPACE] or js_shoot) and current_time % 110 < 25:
        lasers.append(Laser(player_x - 14, player_y - 22))
        lasers.append(Laser(player_x + 14, player_y - 22))

    # Spawn enemies
    if current_time - spawn_timer > 750:
        spawn_timer = current_time
        if random.random() < 0.8:
            x_offset = random.randint(-280, 280)
            enemies.append(Enemy(x_offset, 820))

    # Update stars
    for star in stars:
        star[1] += star[2]
        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    # Update lasers
    for laser in lasers[:]:
        laser.update()
        if laser.y < -40:
            lasers.remove(laser)

    # Update enemies
    for enemy in enemies[:]:
        enemy.update()
        if enemy.z < -120:
            enemies.remove(enemy)
            continue

        # Player collision
        if abs(enemy.screen_x - player_x) < enemy.screen_size + 22 and \
                abs(enemy.screen_y - player_y) < enemy.screen_size + 28:
            health -= 25
            create_explosion(enemy.screen_x, enemy.screen_y)
            enemies.remove(enemy)
            if health <= 0:
                game_over = True
                create_explosion(player_x, player_y)

    # Laser vs Enemy
    for laser in lasers[:]:
        for enemy in enemies[:]:
            if abs(laser.x - enemy.screen_x) < enemy.screen_size + 10 and \
                    abs(laser.y - enemy.screen_y) < enemy.screen_size + 18:
                enemy.health -= 1
                if enemy.health <= 0:
                    score += 100
                    create_explosion(enemy.screen_x, enemy.screen_y)
                    enemies.remove(enemy)
                if laser in lasers:
                    lasers.remove(laser)
                break

    # Update particles
    for p in particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['life'] -= 1
        p['vx'] *= 0.97
        p['vy'] *= 0.97
        if p['life'] <= 0:
            particles.remove(p)

    # ===================== DRAW =====================
    screen.fill((10, 0, 30))  # Deep retro purple space

    # Draw stars (blocky)
    for star in stars:
        size = 1 if star[2] < 2 else 2
        pygame.draw.rect(screen, WHITE, (int(star[0]), int(star[1]), size, size))

    # Draw enemies
    for enemy in enemies:
        enemy.draw()

    # Draw lasers
    for laser in lasers:
        laser.draw()

    # Draw player - Simple 8-bit Arwing
    px, py = int(player_x), int(player_y)
    # Main body
    pygame.draw.polygon(screen, BLUE, [
        (px, py - 32),
        (px - 26, py + 22),
        (px + 26, py + 22)
    ])
    # Wings
    pygame.draw.polygon(screen, BLUE, [
        (px - 26, py + 22),
        (px - 38, py + 34),
        (px - 12, py + 18)
    ])
    pygame.draw.polygon(screen, BLUE, [
        (px + 26, py + 22),
        (px + 38, py + 34),
        (px + 12, py + 18)
    ])
    # Cockpit
    pygame.draw.rect(screen, CYAN, (px - 8, py - 22, 16, 14))
    # Highlights
    pygame.draw.line(screen, WHITE, (px - 18, py + 10), (px + 18, py + 10), 4)

    # Particles (blocky)
    for p in particles:
        alpha = max(60, int(255 * (p['life'] / 30)))
        color = p['color']
        s = pygame.Surface((10, 10), pygame.SRCALPHA)
        s.fill((*color, alpha))
        screen.blit(s, (int(p['x']) - 5, int(p['y']) - 5))

    draw_hud()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()