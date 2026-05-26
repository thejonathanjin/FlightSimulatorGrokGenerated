import pygame
import random
import sys
import math

# ========================= CONFIG =========================
pygame.init()
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Fox Python - Pseudo 3D Rail Shooter")
clock = pygame.time.Clock()
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 220, 0)

# Player
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 8
player_size = 40

# Game variables
score = 0
health = 100
game_over = False
score_multiplier = 1

# Lists
lasers = []
enemies = []
particles = []  # For explosions

font = pygame.font.SysFont("Arial", 36)
big_font = pygame.font.SysFont("Arial", 72)

# ========================= STARFIELD =========================
stars = []
for _ in range(200):
    stars.append([random.randint(0, WIDTH),
                  random.randint(0, HEIGHT),
                  random.uniform(1, 4)])  # speed


# ========================= CLASSES =========================
class Enemy:
    def __init__(self, x, z):
        self.x = x  # screen x
        self.z = z  # depth (distance)
        self.size = 30
        self.health = 2
        self.speed = 3.5

    def update(self):
        self.z -= self.speed
        # Project to screen
        scale = 400 / (self.z + 400)
        self.screen_x = self.x * scale + WIDTH // 2
        self.screen_y = HEIGHT // 2 - 100 + (self.z * 0.3)
        self.screen_size = self.size * scale

    def draw(self):
        scale = 400 / (self.z + 400)
        color = (255, 100 + int(100 * (1 - scale)), 50)
        pygame.draw.polygon(screen, color, [
            (self.screen_x, self.screen_y - self.screen_size),
            (self.screen_x - self.screen_size, self.screen_y + self.screen_size),
            (self.screen_x + self.screen_size, self.screen_y + self.screen_size)
        ])


class Laser:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 15

    def update(self):
        self.y -= self.speed

    def draw(self):
        pygame.draw.line(screen, YELLOW, (self.x - 4, self.y), (self.x - 4, self.y - 25), 6)
        pygame.draw.line(screen, WHITE, (self.x, self.y), (self.x, self.y - 30), 3)


# ========================= FUNCTIONS =========================
def create_explosion(x, y):
    for _ in range(25):
        particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-6, 6),
            'vy': random.uniform(-6, 6),
            'life': random.randint(20, 40),
            'color': random.choice([YELLOW, RED, WHITE])
        })


def draw_hud():
    score_text = font.render(f"SCORE: {score}", True, WHITE)
    health_text = font.render(f"HULL: {health}%", True, GREEN if health > 30 else RED)
    screen.blit(score_text, (20, 20))
    screen.blit(health_text, (WIDTH - 220, 20))


# ========================= MAIN LOOP =========================
running = True
spawn_timer = 0

while running:
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r:
                # Restart
                score = 0
                health = 100
                enemies.clear()
                lasers.clear()
                particles.clear()
                game_over = False

    if game_over:
        screen.fill(BLACK)
        go_text = big_font.render("MISSION FAILED", True, RED)
        restart = font.render("Press R to Restart", True, WHITE)
        final_score = font.render(f"Final Score: {score}", True, YELLOW)
        screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, 200))
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, 320))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 400))
        pygame.display.flip()
        clock.tick(30)
        continue

    # Controls
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player_x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player_y -= player_speed * 0.7
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player_y += player_speed * 0.7

    player_x = max(80, min(WIDTH - 80, player_x))
    player_y = max(HEIGHT // 2, min(HEIGHT - 80, player_y))

    # Shooting
    if keys[pygame.K_SPACE] and current_time % 120 < 20:  # auto-fire feel
        lasers.append(Laser(player_x - 12, player_y - 20))
        lasers.append(Laser(player_x + 12, player_y - 20))

    # Spawn enemies
    if current_time - spawn_timer > 800:
        spawn_timer = current_time
        if random.random() < 0.85:
            x_offset = random.randint(-300, 300)
            enemies.append(Enemy(x_offset, 800))

    # Update stars (scrolling forward effect)
    for star in stars:
        star[1] += star[2]
        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    # Update lasers
    for laser in lasers[:]:
        laser.update()
        if laser.y < 0:
            lasers.remove(laser)

    # Update enemies
    for enemy in enemies[:]:
        enemy.update()
        if enemy.z < -100:
            enemies.remove(enemy)
            continue

        # Collision with player
        if abs(enemy.screen_x - player_x) < enemy.screen_size + 25 and \
                abs(enemy.screen_y - player_y) < enemy.screen_size + 30:
            health -= 25
            create_explosion(enemy.screen_x, enemy.screen_y)
            enemies.remove(enemy)
            if health <= 0:
                game_over = True
                create_explosion(player_x, player_y)

    # Laser vs Enemy collision
    for laser in lasers[:]:
        for enemy in enemies[:]:
            if abs(laser.x - enemy.screen_x) < enemy.screen_size + 8 and \
                    abs(laser.y - enemy.screen_y) < enemy.screen_size + 15:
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
        p['vx'] *= 0.98
        p['vy'] *= 0.98
        if p['life'] <= 0:
            particles.remove(p)

    # ===================== DRAW =====================
    screen.fill((5, 0, 20))  # Deep space

    # Draw stars
    for star in stars:
        size = 1 if star[2] < 2 else 2
        pygame.draw.circle(screen, WHITE, (int(star[0]), int(star[1])), size)

    # Draw enemies
    for enemy in enemies:
        enemy.draw()

    # Draw lasers
    for laser in lasers:
        laser.draw()

    # Draw player (Arwing style)
    pygame.draw.polygon(screen, BLUE, [
        (player_x, player_y - 35),
        (player_x - 28, player_y + 25),
        (player_x - 12, player_y + 15),
        (player_x + 12, player_y + 15),
        (player_x + 28, player_y + 25)
    ])
    pygame.draw.polygon(screen, WHITE, [
        (player_x, player_y - 35),
        (player_x - 28, player_y + 25),
        (player_x + 28, player_y + 25)
    ], 3)

    # Particles
    for p in particles:
        alpha = int(255 * (p['life'] / 40))
        color = (*p['color'][:3], alpha) if len(p['color']) == 3 else p['color']
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(s, p['color'], (4, 4), 4)
        screen.blit(s, (p['x'] - 4, p['y'] - 4))

    draw_hud()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()