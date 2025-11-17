import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (100, 100, 255)

class Player:
    def __init__(self):
        self.width = 40
        self.height = 30
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 80
        self.speed = 5
        self.bullets = []
        self.shoot_delay = 300
        self.last_shot = 0
        
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
            
    def shoot(self):
        if len(self.bullets) == 0:
            self.bullets.append(Bullet(self.x + self.width // 2, self.y, -1))
            
    def update_bullets(self):
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.y < 0:
                self.bullets.remove(bullet)
                
    def draw(self, surface):
        bottom_width = self.width
        bottom_height = 8
        middle_width = self.width * 0.6
        middle_height = 8
        cannon_width = 4
        cannon_height = 8
        
        pygame.draw.rect(surface, WHITE, (self.x, self.y + self.height - bottom_height, bottom_width, bottom_height))
        pygame.draw.rect(surface, WHITE, (self.x + (bottom_width - middle_width) // 2, self.y + self.height - bottom_height - middle_height + 3, middle_width, middle_height))
        pygame.draw.rect(surface, WHITE, (self.x + self.width // 2 - cannon_width // 2, self.y + 5, cannon_width, cannon_height))
        
        for bullet in self.bullets:
            bullet.draw(surface)

class Bullet:
    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.radius = 6
        self.width = 3
        self.height = 8
        self.speed = 15 if direction < 0 else 10
        self.direction = direction
        
    def update(self):
        self.y += self.speed * self.direction
        
    def draw(self, surface):
        color = WHITE if self.direction < 0 else RED
        if self.direction < 0:
            pygame.draw.rect(surface, color, (int(self.x - self.width // 2), int(self.y - self.height // 2), self.width, self.height))
        else:
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.radius)

class Enemy:
    def __init__(self, x, y):
        self.size = 30
        self.x = x
        self.y = y
        self.start_x = x
        self.offset_x = 0
        self.shoot_timer = 0
        self.shoot_delay = random.randint(2000, 5000)
        
    def update(self, offset_x):
        self.offset_x = offset_x
        
    def draw(self, surface):
        pygame.draw.rect(surface, WHITE, (int(self.start_x + self.offset_x), int(self.y), self.size, self.size))

class Shield:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 15
        
    def draw(self, surface):
        pygame.draw.rect(surface, GREEN, (self.x, self.y, self.width, self.height))
        
    def check_collision(self, bullet):
        return (self.x < bullet.x < self.x + self.width and 
                self.y < bullet.y < self.y + self.height)

class Game:
    def __init__(self):
        self.player = Player()
        self.enemies = []
        self.enemy_bullets = []
        self.shields = []
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.win = False
        self.enemy_shoot_timer = 0
        self.time = 0
        self.retry_button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 50)
        self.setup_level()
    
    def reset_game(self):
        self.player = Player()
        self.enemies = []
        self.enemy_bullets = []
        self.shields = []
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.win = False
        self.enemy_shoot_timer = 0
        self.time = 0
        self.setup_level()
        
    def setup_level(self):
        self.enemies = []
        self.enemy_bullets = []
        
        start_x = 100
        start_y = 80
        spacing_x = 60
        spacing_y = 50
        
        for row in range(3):
            for col in range(9):
                x = start_x + col * spacing_x
                y = start_y + row * spacing_y
                self.enemies.append(Enemy(x, y))
        
        self.shields = []
        num_shields = max(0, 5 - self.level)
        if num_shields > 0:
            spacing = WIDTH // (num_shields + 1)
            for i in range(num_shields):
                x = spacing * (i + 1) - 40
                y = HEIGHT - 150
                self.shields.append(Shield(x, y))
                
    def get_shoot_delay(self):
        base_delay = 1200
        return max(400, base_delay - (self.level - 1) * 200)
        
    def update(self):
        if self.game_over or self.win:
            return
            
        keys = pygame.key.get_pressed()
        self.player.move(keys)
        
        if keys[pygame.K_SPACE]:
            self.player.shoot()
            
        self.player.update_bullets()
        
        self.time += 0.05
        enemy_offset_x = math.sin(self.time * 0.5) * 100
        
        delta_time = clock.get_time()
        for enemy in self.enemies:
            enemy.update(enemy_offset_x)
            
            enemy.shoot_timer += delta_time
            if enemy.shoot_timer > enemy.shoot_delay:
                self.enemy_bullets.append(
                    Bullet(enemy.start_x + enemy_offset_x + enemy.size // 2, 
                           enemy.y + enemy.size, 1)
                )
                enemy.shoot_timer = 0
                base_delay = self.get_shoot_delay()
                enemy.shoot_delay = random.randint(int(base_delay * 0.8), int(base_delay * 1.5))
            
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if bullet.y > HEIGHT:
                self.enemy_bullets.remove(bullet)
                
        self.check_collisions()
        
        if not self.enemies:
            if self.level < 4:
                self.level += 1
                self.setup_level()
            else:
                self.win = True
                
    def check_collisions(self):
        for bullet in self.player.bullets[:]:
            for enemy in self.enemies[:]:
                enemy_x = enemy.start_x + enemy.offset_x
                enemy_y = enemy.y
                dx = bullet.x - (enemy_x + enemy.size // 2)
                dy = bullet.y - (enemy_y + enemy.size // 2)
                dist = math.sqrt(dx*dx + dy*dy)
                
                if dist < enemy.size // 2 + bullet.radius:
                    if bullet in self.player.bullets:
                        self.player.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    break
                    
        for bullet in self.enemy_bullets[:]:
            hit_shield = False
            for shield in self.shields:
                if shield.check_collision(bullet):
                    self.enemy_bullets.remove(bullet)
                    hit_shield = True
                    break
                    
            if hit_shield:
                continue
                
            if (self.player.x < bullet.x < self.player.x + self.player.width and
                self.player.y < bullet.y < self.player.y + self.player.height):
                if bullet in self.enemy_bullets:
                    self.enemy_bullets.remove(bullet)
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    
    def draw_lives(self, surface):
        x_start = WIDTH - 150
        y_pos = 20
        for i in range(self.lives):
            ship_x = x_start + i * 40
            bottom_w = 20
            bottom_h = 4
            middle_w = 12
            middle_h = 4
            cannon_w = 2
            cannon_h = 4
            
            pygame.draw.rect(surface, WHITE, (ship_x, y_pos + 10, bottom_w, bottom_h))
            pygame.draw.rect(surface, WHITE, (ship_x + (bottom_w - middle_w) // 2, y_pos + 10 - middle_h + 2, middle_w, middle_h))
            pygame.draw.rect(surface, WHITE, (ship_x + bottom_w // 2 - cannon_w // 2, y_pos + 2, cannon_w, cannon_h))
            
    def draw(self):
        screen.fill(BLACK)
        
        self.player.draw(screen)
        
        for enemy in self.enemies:
            enemy.draw(screen)
            
        for bullet in self.enemy_bullets:
            bullet.draw(screen)
            
        for shield in self.shields:
            shield.draw(screen)
            
        font = pygame.font.Font(None, 36)
        level_text = font.render(f"Level: {self.level}", True, WHITE)
        screen.blit(level_text, (10, 10))
        
        self.draw_lives(screen)
        
        if self.game_over:
            screen.fill(BLACK)
            
            big_font = pygame.font.Font(None, 72)
            game_over_text = big_font.render("you ded", True, RED)
            text_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
            screen.blit(game_over_text, text_rect)
            
            pygame.draw.rect(screen, WHITE, self.retry_button_rect, 2)
            button_font = pygame.font.Font(None, 48)
            button_text = button_font.render("try again", True, WHITE)
            button_text_rect = button_text.get_rect(center=self.retry_button_rect.center)
            screen.blit(button_text, button_text_rect)
            
        if self.win:
            win_text = font.render("YOU WIN!", True, GREEN)
            text_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(win_text, text_rect)
            
        pygame.display.flip()

def main():
    game = Game()
    running = True
    
    while running:
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game.game_over:
                    mouse_pos = pygame.mouse.get_pos()
                    if game.retry_button_rect.collidepoint(mouse_pos):
                        game.reset_game()
                
        game.update()
        game.draw()
        
    pygame.quit()

if __name__ == "__main__":
    main()
