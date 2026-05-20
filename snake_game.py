import pygame
import sys
import random
import math
import json
import time

pygame.init()

WIDTH = 800
HEIGHT = 600
CELL_SIZE = 20

BLACK = (10, 10, 20)
WHITE = (255, 255, 255)
GREEN = (50, 220, 50)
DARK_GREEN = (30, 150, 30)
RED = (255, 80, 80)
ORANGE = (255, 150, 50)
GOLD = (255, 215, 0)
ACCENT_BLUE = (100, 180, 255)
ACCENT_PURPLE = (150, 100, 200)
GRID_COLOR = (30, 30, 40)
CYAN = (50, 200, 255)
PINK = (255, 100, 180)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("贪吃蛇大作战")

def get_font(size):
    font_paths = [
        'C:/Windows/Fonts/simhei.ttf',
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simsun.ttc',
        'C:/Windows/Fonts/simkai.ttf',
        'C:/Windows/Fonts/simfang.ttf',
        pygame.font.get_default_font()
    ]
    for font_path in font_paths:
        try:
            return pygame.font.Font(font_path, size)
        except:
            continue
    return pygame.font.Font(None, size)

font_large = get_font(64)
font_medium = get_font(36)
font_small = get_font(28)
font_tiny = get_font(20)
clock = pygame.time.Clock()

class Particle:
    def __init__(self, x, y, color, velocity=3):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 6)
        self.speed_x = random.uniform(-velocity, velocity)
        self.speed_y = random.uniform(-velocity, velocity)
        self.life = 1.0
        self.gravity = 0.1
    
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += self.gravity
        self.life -= 0.02
        self.size *= 0.97
    
    def draw(self):
        if self.life > 0:
            alpha = int(self.life * 255)
            pygame.draw.circle(screen, (self.color[0], self.color[1], self.color[2], alpha),
                              (int(self.x), int(self.y)), int(self.size))

class Snake:
    def __init__(self):
        self.body = [(WIDTH // 2, HEIGHT // 2)]
        self.direction = (CELL_SIZE, 0)
        self.next_direction = (CELL_SIZE, 0)
        self.grow = False
        self.base_speed = 6
        self.speed = self.base_speed
        self.color_scheme = 0
        self.is_invincible = False
        self.invincible_timer = 0
        self.eating_streak = 0

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        if self.grow:
            self.body = [new_head] + self.body
            self.grow = False
            self.eating_streak += 1
        else:
            self.body = [new_head] + self.body[:-1]
        
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False

    def change_direction(self, new_direction):
        opposite = (-self.direction[0], -self.direction[1])
        if new_direction != opposite:
            self.next_direction = new_direction

    def check_collision(self, obstacles):
        head = self.body[0]
        if head[0] < 0 or head[0] >= WIDTH or head[1] < 60 or head[1] >= HEIGHT:
            return True if not self.is_invincible else False
        if head in self.body[1:]:
            return True if not self.is_invincible else False
        for obs in obstacles:
            if head == obs.position:
                return True if not self.is_invincible else False
        return False

    def draw(self):
        colors = [
            [(50, 220, 50), (30, 150, 30)],
            [(100, 180, 255), (50, 120, 200)],
            [(255, 150, 100), (200, 100, 50)],
            [(180, 100, 255), (120, 50, 200)],
            [(50, 200, 255), (30, 150, 200)],
            [(255, 100, 180), (200, 50, 130)]
        ]
        main_color, dark_color = colors[self.color_scheme]
        
        for i, segment in enumerate(self.body):
            x, y = segment
            
            if i == 0 and self.is_invincible:
                alpha = 150 + int(100 * math.sin(pygame.time.get_ticks() / 100))
            else:
                alpha = max(50, 255 - i * 10)
            
            if i == 0:
                color = main_color
            else:
                ratio = i / len(self.body)
                r = int(main_color[0] * (1 - ratio) + dark_color[0] * ratio)
                g = int(main_color[1] * (1 - ratio) + dark_color[1] * ratio)
                b = int(main_color[2] * (1 - ratio) + dark_color[2] * ratio)
                color = (r, g, b)

            shadow_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surface, (0, 0, 0, 50), (2, 2, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=6)
            screen.blit(shadow_surface, (x, y))

            body_surface = pygame.Surface((CELL_SIZE - 2, CELL_SIZE - 2), pygame.SRCALPHA)
            body_surface.fill((color[0], color[1], color[2], alpha))
            pygame.draw.rect(body_surface, color, body_surface.get_rect(), border_radius=6)
            screen.blit(body_surface, (x, y))

            if i == 0:
                eye_size = 4
                eye_offset = 5
                dir_x, dir_y = self.direction

                if dir_x > 0:
                    pygame.draw.circle(screen, WHITE, (x + CELL_SIZE - eye_offset, y + eye_offset + 3), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + CELL_SIZE - eye_offset, y + CELL_SIZE - eye_offset - 3), eye_size)
                    pygame.draw.circle(screen, BLACK, (x + CELL_SIZE - eye_offset + 1, y + eye_offset + 3), eye_size // 2)
                    pygame.draw.circle(screen, BLACK, (x + CELL_SIZE - eye_offset + 1, y + CELL_SIZE - eye_offset - 3), eye_size // 2)
                elif dir_x < 0:
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + eye_offset + 3), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + CELL_SIZE - eye_offset - 3), eye_size)
                    pygame.draw.circle(screen, BLACK, (x + eye_offset - 1, y + eye_offset + 3), eye_size // 2)
                    pygame.draw.circle(screen, BLACK, (x + eye_offset - 1, y + CELL_SIZE - eye_offset - 3), eye_size // 2)
                elif dir_y > 0:
                    pygame.draw.circle(screen, WHITE, (x + eye_offset + 3, y + CELL_SIZE - eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + CELL_SIZE - eye_offset - 3, y + CELL_SIZE - eye_offset), eye_size)
                    pygame.draw.circle(screen, BLACK, (x + eye_offset + 3, y + CELL_SIZE - eye_offset + 1), eye_size // 2)
                    pygame.draw.circle(screen, BLACK, (x + CELL_SIZE - eye_offset - 3, y + CELL_SIZE - eye_offset + 1), eye_size // 2)
                else:
                    pygame.draw.circle(screen, WHITE, (x + eye_offset + 3, y + eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + CELL_SIZE - eye_offset - 3, y + eye_offset), eye_size)
                    pygame.draw.circle(screen, BLACK, (x + eye_offset + 3, y + eye_offset - 1), eye_size // 2)
                    pygame.draw.circle(screen, BLACK, (x + CELL_SIZE - eye_offset - 3, y + eye_offset - 1), eye_size // 2)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.pulse = 0
        self.type = 'normal'
        self.spawn_time = pygame.time.get_ticks()

    def generate_position(self, snake_body, obstacles):
        hud_height = 60
        while True:
            x = random.randint(1, (WIDTH - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
            y = random.randint(hud_height // CELL_SIZE, (HEIGHT - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
            if (x, y) not in snake_body and not any(obs.position == (x, y) for obs in obstacles):
                return (x, y)
    
    def spawn(self, snake_body, obstacles, level=1):
        self.position = self.generate_position(snake_body, obstacles)
        self.pulse = 0
        self.spawn_time = pygame.time.get_ticks()
        
        rand = random.random()
        if rand < 0.1 + level * 0.02:
            self.type = 'super'
        elif rand < 0.25 + level * 0.03:
            self.type = 'bonus'
        else:
            self.type = 'normal'

    def draw(self):
        self.pulse = (self.pulse + 0.15) % (2 * 3.14159)
        pulse_size = int(4 * abs(math.sin(self.pulse)))
        x, y = self.position

        if self.type == 'super':
            colors = [(255, 0, 255), (255, 100, 255), (200, 0, 200)]
            main_color = colors[int(self.pulse * 3) % 3]
            glow_color = (255, 100, 255)
        elif self.type == 'bonus':
            colors = [(255, 215, 0), (255, 180, 50), (255, 255, 100)]
            main_color = colors[int(self.pulse * 2) % 3]
            glow_color = (255, 200, 50)
        else:
            main_color = RED
            glow_color = (255, 50, 50)

        glow_surface = pygame.Surface((CELL_SIZE + pulse_size * 4, CELL_SIZE + pulse_size * 4), pygame.SRCALPHA)
        glow_radius = CELL_SIZE // 2 + pulse_size
        pygame.draw.circle(glow_surface, (*glow_color, 60), (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surface, (x - pulse_size * 2, y - pulse_size * 2))

        pygame.draw.rect(screen, (0, 0, 0), (x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=8)
        pygame.draw.rect(screen, main_color, (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=6)

        highlight = pygame.Surface((CELL_SIZE // 2, CELL_SIZE // 3), pygame.SRCALPHA)
        pygame.draw.rect(highlight, (255, 255, 255, 180), highlight.get_rect(), border_radius=3)
        screen.blit(highlight, (x + 3, y + 3))

        if self.type == 'bonus':
            star_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            star_points = [(CELL_SIZE//2, 0), (CELL_SIZE//2+3, CELL_SIZE//3),
                          (CELL_SIZE, CELL_SIZE//3), (CELL_SIZE//2+4, CELL_SIZE//2),
                          (CELL_SIZE//2+6, CELL_SIZE), (CELL_SIZE//2, CELL_SIZE//2+4),
                          (CELL_SIZE//2-6, CELL_SIZE), (CELL_SIZE//2-4, CELL_SIZE//2),
                          (0, CELL_SIZE//3), (CELL_SIZE//2-3, CELL_SIZE//3)]
            pygame.draw.polygon(star_surface, (255, 255, 255), star_points)
            screen.blit(star_surface, (x, y))
        elif self.type == 'super':
            lightning_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            lightning = [(CELL_SIZE//2, 2), (CELL_SIZE-2, CELL_SIZE//2), 
                        (CELL_SIZE//2, CELL_SIZE-2), (2, CELL_SIZE//2), (CELL_SIZE//2, 2)]
            pygame.draw.polygon(lightning_surface, (255, 255, 255), lightning)
            screen.blit(lightning_surface, (x, y))

class Obstacle:
    def __init__(self, position):
        self.position = position
        self.rotation = 0
    
    def draw(self):
        self.rotation = (self.rotation + 0.5) % 360
        x, y = self.position
        
        obstacle_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(obstacle_surface, (80, 80, 100), (0, 0, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=4)
        
        inner_rect = pygame.Surface((CELL_SIZE - 8, CELL_SIZE - 8), pygame.SRCALPHA)
        pygame.draw.rect(inner_rect, (60, 60, 80), inner_rect.get_rect(), border_radius=2)
        obstacle_surface.blit(inner_rect, (4, 4))
        
        screen.blit(obstacle_surface, (x, y))

class PowerUp:
    TYPES = {
        'speed': {'color': CYAN, 'effect': '加速', 'duration': 5000},
        'slow': {'color': ORANGE, 'effect': '减速', 'duration': 5000},
        'invincible': {'color': PINK, 'effect': '无敌', 'duration': 8000},
        'grow': {'color': GREEN, 'effect': '增长', 'duration': 0}
    }
    
    def __init__(self):
        self.position = (0, 0)
        self.type = 'speed'
        self.pulse = 0
        self.active = False
        self.spawn_time = 0
    
    def generate_position(self, snake_body, obstacles, food_position):
        hud_height = 60
        while True:
            x = random.randint(1, (WIDTH - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
            y = random.randint(hud_height // CELL_SIZE, (HEIGHT - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
            if (x, y) not in snake_body and \
               not any(obs.position == (x, y) for obs in obstacles) and \
               (x, y) != food_position:
                return (x, y)
    
    def spawn(self, snake_body, obstacles, food_position):
        self.position = self.generate_position(snake_body, obstacles, food_position)
        self.type = random.choice(list(PowerUp.TYPES.keys()))
        self.pulse = 0
        self.active = True
        self.spawn_time = pygame.time.get_ticks()
    
    def draw(self):
        if not self.active:
            return
        
        self.pulse = (self.pulse + 0.2) % (2 * 3.14159)
        pulse_size = int(3 * abs(math.sin(self.pulse)))
        x, y = self.position
        
        color = PowerUp.TYPES[self.type]['color']
        
        glow_surface = pygame.Surface((CELL_SIZE + pulse_size * 4, CELL_SIZE + pulse_size * 4), pygame.SRCALPHA)
        glow_radius = CELL_SIZE // 2 + pulse_size
        pygame.draw.circle(glow_surface, (*color, 80), (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surface, (x - pulse_size * 2, y - pulse_size * 2))
        
        pygame.draw.rect(screen, color, (x, y, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=6)
        
        icon_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        if self.type == 'speed':
            pygame.draw.polygon(icon_surface, WHITE, [(CELL_SIZE//2, 2), (CELL_SIZE-4, CELL_SIZE//2), (CELL_SIZE//2, CELL_SIZE-2), (4, CELL_SIZE//2)])
        elif self.type == 'slow':
            pygame.draw.circle(icon_surface, WHITE, (CELL_SIZE//2, CELL_SIZE//2), 6)
            pygame.draw.line(icon_surface, BLACK, (CELL_SIZE//2-4, CELL_SIZE//2), (CELL_SIZE//2+4, CELL_SIZE//2), 2)
        elif self.type == 'invincible':
            pygame.draw.circle(icon_surface, WHITE, (CELL_SIZE//2, CELL_SIZE//2), 7, 2)
        elif self.type == 'grow':
            pygame.draw.rect(icon_surface, WHITE, (4, CELL_SIZE//4, CELL_SIZE-8, CELL_SIZE//2), border_radius=2)
        screen.blit(icon_surface, (x, y))

class Background:
    def __init__(self):
        self.stars = []
        for _ in range(100):
            self.stars.append({
                'x': random.randint(0, WIDTH),
                'y': random.randint(0, HEIGHT),
                'size': random.randint(1, 3),
                'speed': random.uniform(0.1, 0.5),
                'alpha': random.randint(50, 150),
                'twinkle': random.uniform(0, 3.14)
            })
        self.gradient_surface = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            color = (
                int(10 + ratio * 5),
                int(10 + ratio * 10),
                int(20 + ratio * 20)
            )
            pygame.draw.line(self.gradient_surface, color, (0, y), (WIDTH, y))

    def update(self):
        for star in self.stars:
            star['y'] += star['speed']
            star['twinkle'] += 0.05
            star['alpha'] = 50 + int(100 * abs(math.sin(star['twinkle'])))
            if star['y'] > HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, WIDTH)

    def draw(self):
        screen.blit(self.gradient_surface, (0, 0))
        for star in self.stars:
            pygame.draw.circle(screen, (255, 255, 255, star['alpha']), 
                              (int(star['x']), int(star['y'])), star['size'])

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.obstacles = []
        self.power_up = PowerUp()
        self.background = Background()
        self.score = 0
        self.high_score = self.load_high_score()
        self.game_over = False
        self.start_screen = True
        self.paused = False
        self.particles = []
        self.difficulty = 1
        self.level = 1
        self.food_eaten = 0
        self.game_time = 0
        self.start_time = 0
        self.active_power_up = None
        self.power_up_end_time = 0
        self.combo = 0
        self.last_eat_time = 0

    def load_high_score(self):
        try:
            with open('snake_highscore.json', 'r') as f:
                data = json.load(f)
                return data.get('high_score', 0)
        except:
            return 0

    def save_high_score(self):
        try:
            with open('snake_highscore.json', 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except:
            pass

    def reset(self):
        self.snake = Snake()
        self.snake.base_speed = 6 + self.difficulty * 2
        self.obstacles = self.generate_obstacles()
        self.food = Food()
        self.food.spawn(self.snake.body, self.obstacles, self.level)
        self.power_up = PowerUp()
        self.power_up.active = False
        self.score = 0
        self.game_over = False
        self.paused = False
        self.particles = []
        self.food_eaten = 0
        self.game_time = 0
        self.start_time = time.time()
        self.active_power_up = None
        self.power_up_end_time = 0
        self.combo = 0

    def generate_obstacles(self):
        obstacles = []
        num_obstacles = self.level * 2 + self.difficulty
        hud_height = 60
        
        for _ in range(min(num_obstacles, 15)):
            while True:
                x = random.randint(1, (WIDTH - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
                y = random.randint(hud_height // CELL_SIZE, (HEIGHT - CELL_SIZE * 3) // CELL_SIZE) * CELL_SIZE
                
                too_close_to_center = abs(x - WIDTH//2) < 100 and abs(y - HEIGHT//2) < 100
                if not too_close_to_center:
                    obstacles.append(Obstacle((x, y)))
                    break
        
        return obstacles

    def create_particles(self, x, y, color, count=8):
        for _ in range(count):
            self.particles.append(Particle(x + CELL_SIZE // 2, y + CELL_SIZE // 2, color))

    def check_level_up(self):
        if self.food_eaten >= self.level * 10:
            self.level += 1
            self.obstacles = self.generate_obstacles()
            self.snake.base_speed = min(self.snake.base_speed + 1, 15)
            self.create_particles(WIDTH//2, HEIGHT//2, GOLD, 20)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_high_score()
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                if self.start_screen:
                    if 200 < mouse_x < 600:
                        if 200 < mouse_y < 280:
                            self.difficulty = 1
                            self.start_screen = False
                            self.reset()
                        elif 300 < mouse_y < 380:
                            self.difficulty = 2
                            self.start_screen = False
                            self.reset()
                        elif 400 < mouse_y < 480:
                            self.difficulty = 3
                            self.start_screen = False
                            self.reset()
                elif self.game_over:
                    self.reset()
            if event.type == pygame.KEYDOWN:
                if not self.start_screen and not self.game_over:
                    if event.key == pygame.K_p or event.key == pygame.K_PAUSE:
                        self.paused = not self.paused
                    elif event.key == pygame.K_ESCAPE:
                        self.start_screen = True
                        self.save_high_score()
                    elif event.key == pygame.K_c:
                        self.snake.color_scheme = (self.snake.color_scheme + 1) % 6
                elif event.key == pygame.K_ESCAPE:
                    self.save_high_score()
                    pygame.quit()
                    sys.exit()
                
                if not self.start_screen and not self.game_over:
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_KP_8):
                        self.snake.change_direction((0, -CELL_SIZE))
                    elif event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_KP_5):
                        self.snake.change_direction((0, CELL_SIZE))
                    elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_KP_4):
                        self.snake.change_direction((-CELL_SIZE, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_KP_6):
                        self.snake.change_direction((CELL_SIZE, 0))

    def update(self):
        if self.start_screen or self.game_over:
            return

        self.background.update()
        self.game_time = int(time.time() - self.start_time)
        
        if self.active_power_up and pygame.time.get_ticks() > self.power_up_end_time:
            if self.active_power_up == 'speed':
                self.snake.speed = self.snake.base_speed
            elif self.active_power_up == 'slow':
                self.snake.speed = self.snake.base_speed
            self.active_power_up = None

        if not self.paused:
            self.snake.move()

            if self.snake.check_collision(self.obstacles):
                self.game_over = True
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()
                return

            if self.snake.body[0] == self.food.position:
                self.snake.grow = True
                now = pygame.time.get_ticks()
                
                if now - self.last_eat_time < 2000:
                    self.combo += 1
                else:
                    self.combo = 1
                self.last_eat_time = now
                
                combo_multiplier = min(self.combo, 5)
                
                if self.food.type == 'super':
                    points = 50 * combo_multiplier
                    self.create_particles(*self.food.position, (255, 0, 255), 15)
                elif self.food.type == 'bonus':
                    points = 30 * combo_multiplier
                    self.create_particles(*self.food.position, GOLD, 12)
                else:
                    points = 10 * combo_multiplier
                    self.create_particles(*self.food.position, RED, 8)
                
                self.score += points
                self.food_eaten += 1
                
                self.food.spawn(self.snake.body, self.obstacles, self.level)
                
                new_speed = self.snake.base_speed + (self.score // 150)
                max_speed = 20 + self.difficulty * 2
                self.snake.speed = min(new_speed, max_speed)
                
                self.check_level_up()
                
                if random.random() < 0.15:
                    self.power_up.spawn(self.snake.body, self.obstacles, self.food.position)

            if self.power_up.active and self.snake.body[0] == self.power_up.position:
                self.create_particles(*self.power_up.position, PowerUp.TYPES[self.power_up.type]['color'], 10)
                
                if self.power_up.type == 'speed':
                    self.snake.speed = self.snake.base_speed * 1.5
                    self.active_power_up = 'speed'
                elif self.power_up.type == 'slow':
                    self.snake.speed = self.snake.base_speed * 0.6
                    self.active_power_up = 'slow'
                elif self.power_up.type == 'invincible':
                    self.snake.is_invincible = True
                    self.snake.invincible_timer = 80
                elif self.power_up.type == 'grow':
                    self.snake.grow = True
                    self.snake.grow = True
                
                if PowerUp.TYPES[self.power_up.type]['duration'] > 0:
                    self.power_up_end_time = pygame.time.get_ticks() + PowerUp.TYPES[self.power_up.type]['duration']
                
                self.power_up.active = False

        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)

    def draw_grid(self):
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (x, 60), (x, HEIGHT), 1)
        for y in range(60, HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y), 1)

    def draw_border(self):
        border_color = (80, 80, 100)
        border_width = 3
        pygame.draw.rect(screen, border_color, (0, 60, WIDTH, border_width))
        pygame.draw.rect(screen, border_color, (0, HEIGHT - border_width, WIDTH, border_width))
        pygame.draw.rect(screen, border_color, (0, 60, border_width, HEIGHT - 60))
        pygame.draw.rect(screen, border_color, (WIDTH - border_width, 60, border_width, HEIGHT - 60))

    def draw_start_screen(self):
        screen.fill(BLACK)
        self.background.update()
        self.background.draw()

        title_shadow = font_large.render("贪吃蛇大作战", True, (0, 0, 0))
        title = font_large.render("贪吃蛇大作战", True, GREEN)

        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 60 + 3))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        snake_icon = pygame.Surface((120, 45), pygame.SRCALPHA)
        for i in range(7):
            color = GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(snake_icon, color, (5 + i * 16, 10, 14, 22), border_radius=5)
        screen.blit(snake_icon, (WIDTH // 2 - snake_icon.get_width() // 2, 140))

        subtitle = font_small.render("选择难度开始游戏", True, ACCENT_BLUE)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 185))

        buttons = [
            ("简单", 220, GREEN),
            ("中等", 320, ORANGE),
            ("困难", 420, RED)
        ]

        for text, y, color in buttons:
            button_surface = pygame.Surface((400, 60), pygame.SRCALPHA)
            pygame.draw.rect(button_surface, (*color, 20), button_surface.get_rect(), border_radius=10)
            pygame.draw.rect(button_surface, color, button_surface.get_rect(), 2, border_radius=10)
            
            text_surf = font_medium.render(text, True, WHITE)
            button_surface.blit(text_surf, (200 - text_surf.get_width() // 2, 15))
            
            screen.blit(button_surface, (200, y))

        if self.high_score > 0:
            hs_text = font_small.render(f"最高分: {self.high_score}", True, GOLD)
            screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT - 60))

        controls_text = font_tiny.render("方向键/WASD控制 | P暂停 | C换色 | ESC返回", True, (100, 100, 120))
        screen.blit(controls_text, (WIDTH // 2 - controls_text.get_width() // 2, HEIGHT - 30))

    def draw_game_over_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        screen.blit(overlay, (0, 0))

        game_over_shadow = font_large.render("游戏结束", True, (0, 0, 0))
        game_over = font_large.render("游戏结束", True, RED)

        screen.blit(game_over_shadow, (WIDTH // 2 - game_over.get_width() // 2 + 3, HEIGHT // 3 + 3))
        screen.blit(game_over, (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 3))

        score = font_medium.render(f"得分: {self.score}", True, WHITE)
        screen.blit(score, (WIDTH // 2 - score.get_width() // 2, HEIGHT // 2 - 60))

        level_text = font_small.render(f"关卡: {self.level}", True, ACCENT_BLUE)
        screen.blit(level_text, (WIDTH // 2 - level_text.get_width() // 2, HEIGHT // 2 - 20))

        food_text = font_small.render(f"吃掉食物: {self.food_eaten}", True, GREEN)
        screen.blit(food_text, (WIDTH // 2 - food_text.get_width() // 2, HEIGHT // 2 + 20))

        time_text = font_small.render(f"游戏时间: {self.game_time}秒", True, ORANGE)
        screen.blit(time_text, (WIDTH // 2 - time_text.get_width() // 2, HEIGHT // 2 + 60))

        if self.score == self.high_score and self.score > 0:
            new_record = font_small.render("🎉 新纪录! 🎉", True, GOLD)
            screen.blit(new_record, (WIDTH // 2 - new_record.get_width() // 2, HEIGHT // 2 + 100))

        restart = font_small.render("点击任意位置重新开始", True, (120, 120, 140))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, HEIGHT // 2 + 140))

    def draw_paused_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        paused_text = font_large.render("暂停", True, WHITE)
        screen.blit(paused_text, (WIDTH // 2 - paused_text.get_width() // 2, HEIGHT // 2 - 30))

        hint_text = font_small.render("按 P 继续游戏", True, (150, 150, 180))
        screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, HEIGHT // 2 + 30))

    def draw_hud(self):
        hud_bg = pygame.Surface((WIDTH, 60), pygame.SRCALPHA)
        pygame.draw.rect(hud_bg, (0, 0, 0, 180), hud_bg.get_rect())
        pygame.draw.line(hud_bg, (50, 50, 70), (0, 59), (WIDTH, 59))
        screen.blit(hud_bg, (0, 0))

        score_text = font_small.render(f"得分: {self.score}", True, WHITE)
        screen.blit(score_text, (20, 12))

        if self.high_score > 0:
            hs_text = font_small.render(f"最高: {self.high_score}", True, GOLD)
            screen.blit(hs_text, (WIDTH - hs_text.get_width() - 20, 12))

        level_text = font_small.render(f"关卡: {self.level}", True, ACCENT_BLUE)
        screen.blit(level_text, (WIDTH // 2 - level_text.get_width() // 2, 12))

        difficulty_text = font_tiny.render(f"难度: {'简单' if self.difficulty == 1 else '中等' if self.difficulty == 2 else '困难'}", True, ORANGE)
        screen.blit(difficulty_text, (20, 38))

        time_text = font_tiny.render(f"时间: {self.game_time}s", True, CYAN)
        screen.blit(time_text, (WIDTH // 2 - time_text.get_width() // 2, 38))

        color_hint = font_tiny.render("C换色 | ESC返回", True, ACCENT_PURPLE)
        screen.blit(color_hint, (WIDTH - color_hint.get_width() - 20, 38))

        if self.active_power_up:
            power_text = font_tiny.render(f"道具: {PowerUp.TYPES[self.active_power_up]['effect']}", True, PINK)
            remaining_time = max(0, (self.power_up_end_time - pygame.time.get_ticks()) // 1000)
            if remaining_time > 0:
                power_text = font_tiny.render(f"道具: {PowerUp.TYPES[self.active_power_up]['effect']} ({remaining_time}s)", True, PINK)
            screen.blit(power_text, (20, 38))
        
        if self.combo > 1:
            combo_text = font_tiny.render(f"连击 x{self.combo}", True, ORANGE)
            screen.blit(combo_text, (WIDTH // 2 - combo_text.get_width() // 2, 38))

    def draw(self):
        if self.start_screen:
            self.draw_start_screen()
        else:
            screen.fill(BLACK)
            self.background.draw()
            self.draw_grid()
            self.draw_border()
            
            for obs in self.obstacles:
                obs.draw()
            
            self.snake.draw()
            self.food.draw()
            
            if self.power_up.active:
                self.power_up.draw()
            
            for particle in self.particles:
                particle.draw()
            
            if self.game_over:
                self.draw_game_over_screen()
            elif self.paused:
                self.draw_paused_screen()
            else:
                self.draw_hud()

        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            clock.tick(self.snake.speed)

if __name__ == "__main__":
    game = Game()
    game.run()
