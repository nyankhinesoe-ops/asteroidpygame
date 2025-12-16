import pygame
import random
import sys

#CONFIG
WIDTH, HEIGHT = 800, 500
FPS = 60

BG = (18, 22, 30)
TEXT = (240, 240, 240)

SHIP_SPEED = 6
BULLET_SPEED = 8
AST_SPEED_BASE = 2
AST_SPEED_LEVEL = 0.5

SHOOT_COOLDOWN = 0.25  # seconds between shots


#HELPERS 
def draw_text(screen, text, size, x, y, color=TEXT):
    font = pygame.font.Font(None, size)
    surf = font.render(text, True, color)
    screen.blit(surf, (x, y))


#CLASSES 
class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 15, HEIGHT - 50, 30, 30)

    def update(self, keys):
        if keys[pygame.K_LEFT]:
            self.rect.x -= SHIP_SPEED
        if keys[pygame.K_RIGHT]:
            self.rect.x += SHIP_SPEED
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))

    def draw(self, screen):
        pygame.draw.rect(screen, (90, 200, 255), self.rect, border_radius=6)


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 3, y - 10, 6, 10)

    def update(self):
        self.rect.y -= BULLET_SPEED

    def off_screen(self):
        return self.rect.bottom < 0

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 240, 200), self.rect)


class Asteroid:
    def __init__(self, level):
        size = random.randint(20, 40)
        x = random.randint(0, WIDTH - size)
        y = -size
        self.rect = pygame.Rect(x, y, size, size)
        self.speed = AST_SPEED_BASE + (level - 1) * AST_SPEED_LEVEL

    def update(self):
        self.rect.y += self.speed

    def off_screen(self):
        return self.rect.top > HEIGHT

    def draw(self, screen):
        pygame.draw.ellipse(screen, (200, 200, 200), self.rect)


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.player = Player()
        self.bullets = []
        self.asteroids = []

        self.score = 0
        self.level = 1

        self.spawn_timer = 0
        self.game_over = False

        self.shoot_cd = 0.0  # seconds

    def shoot(self):
        if self.game_over:
            return
        if self.shoot_cd > 0:
            return

        self.shoot_cd = SHOOT_COOLDOWN
        self.bullets.append(Bullet(self.player.rect.centerx, self.player.rect.top))

    def update(self, dt, keys):
        if self.game_over:
            return

        self.player.update(keys)

        # cooldown timer
        if self.shoot_cd > 0:
            self.shoot_cd -= dt
            if self.shoot_cd < 0:
                self.shoot_cd = 0

        # spawn asteroids (faster spawns at higher levels)
        self.spawn_timer += 1
        if self.spawn_timer > max(20, 80 - self.level * 10):
            self.spawn_timer = 0
            self.asteroids.append(Asteroid(self.level))

        # update bullets
        for b in self.bullets:
            b.update()
        self.bullets = [b for b in self.bullets if not b.off_screen()]

        # update asteroids
        for a in self.asteroids:
            a.update()
        self.asteroids = [a for a in self.asteroids if not a.off_screen()]

        # bullet vs asteroid collisions
        for b in self.bullets[:]:
            for a in self.asteroids[:]:
                if b.rect.colliderect(a.rect):
                    self.bullets.remove(b)
                    self.asteroids.remove(a)
                    self.score += 1
                    if self.score % 10 == 0:
                        self.level += 1
                    break

        # asteroid vs player collision
        for a in self.asteroids:
            if a.rect.colliderect(self.player.rect):
                self.game_over = True
                break

    def draw(self, screen):
        screen.fill(BG)

        for a in self.asteroids:
            a.draw(screen)
        for b in self.bullets:
            b.draw(screen)

        self.player.draw(screen)

        # UI bar
        pygame.draw.rect(screen, (28, 33, 44), pygame.Rect(0, 0, WIDTH, 50))
        draw_text(screen, f"Score: {self.score}", 24, 10, 14)
        draw_text(screen, f"Level: {self.level}", 24, 150, 14)
        draw_text(screen, "←/→ move   Space shoot   R restart   ESC quit", 22, 320, 15)

        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "GAME OVER", 60, WIDTH // 2 - 160, HEIGHT // 2 - 40, (255, 220, 120))
            draw_text(screen, "Press R to Restart", 30, WIDTH // 2 - 140, HEIGHT // 2 + 20)


#MAIN 
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Simple Asteroids")
    clock = pygame.time.Clock()

    game = Game()

    while True:
        dt = clock.tick(FPS) / 1000.0
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    game.shoot()
                if event.key == pygame.K_r:
                    game.reset()

        game.update(dt, keys)
        game.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    main()
