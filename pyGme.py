import pygame
import random
import sys

pygame.init()
pygame.mixer.init()

# --- Параметри ---
WIDTH, HEIGHT = 800, 600
TILE_SIZE = 40
TILES_X = WIDTH // TILE_SIZE
TILES_Y = HEIGHT // TILE_SIZE
WORLD_SIZE = 5
clock = pygame.time.Clock()

# --- Створюємо екран Першим! ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Лабіринт")


# --- Звуки ---
class SoundManager:
    def __init__(self):
        self.win_sound = pygame.mixer.Sound("sfx-9.wav")
        self.background_sound = pygame.mixer.Sound("background_sound.wav")
        self.choose_sound = pygame.mixer.Sound("sfx-8.wav")

    def play_background(self):
        self.background_sound.play(-1)

    def stop_background(self):
        self.background_sound.stop()

    def play_win(self):
        pygame.mixer.Sound.play(self.win_sound)

    def play_choose(self):
        self.choose_sound.play()


sounds = SoundManager()


# --- Текстури ---
class TextureManager:
    def __init__(self):
        # convert() тепер без помилки, бо екран вже створено
        self.wall = pygame.transform.scale(pygame.image.load("Wall.jpg").convert(), (TILE_SIZE, TILE_SIZE))
        self.floor = pygame.transform.scale(pygame.image.load("Floor.jpg").convert(), (TILE_SIZE, TILE_SIZE))
        self.finish = pygame.transform.scale(pygame.image.load("Finish.png").convert_alpha(), (TILE_SIZE, TILE_SIZE))
        self.player = pygame.transform.scale(pygame.image.load("player.png").convert_alpha(), (TILE_SIZE, TILE_SIZE))
        self.player_left = pygame.transform.flip(self.player, True, False)


textures = TextureManager()


# --- Гравець ---
class Player:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.speed = speed
        self.facing_right = True

    def move(self, keys, can_move_func):
        new_x, new_y = self.x, self.y
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            new_x -= self.speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            new_x += self.speed
            self.facing_right = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            new_y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            new_y += self.speed

        if can_move_func(new_x, self.y):
            self.x = new_x
        if can_move_func(self.x, new_y):
            self.y = new_y

    def draw(self, surface):
        if self.facing_right:
            surface.blit(textures.player, (self.x, self.y))
        else:
            surface.blit(textures.player_left, (self.x, self.y))


player = Player(TILE_SIZE, TILE_SIZE, 4)


# --- Лабіринт ---
class Labyrinth:
    def __init__(self):
        self.labyrinths = {(x, y): self.generate_maze(TILES_X, TILES_Y)
                           for x in range(WORLD_SIZE) for y in range(WORLD_SIZE)}
        self.add_doors_with_corridors()
        self.exit_cell = (random.randint(0, WORLD_SIZE - 1), random.randint(0, WORLD_SIZE - 1))
        self.lab_exit = self.labyrinths[self.exit_cell]
        self.exit_tile = self.choose_exit_tile()

    def generate_maze(self, width, height):
        maze = [["#" for _ in range(width)] for _ in range(height)]

        def carve(x, y):
            maze[y][x] = " "
            directions = [(2, 0), (-2, 0), (0, 2), (0, -2)]
            random.shuffle(directions)
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if 1 <= nx < width - 1 and 1 <= ny < height - 1 and maze[ny][nx] == "#":
                    maze[y + dy // 2][x + dx // 2] = " "
                    carve(nx, ny)

        carve(1, 1)
        return maze

    def add_doors_with_corridors(self):
        corridor_size = 1
        for x in range(WORLD_SIZE):
            for y in range(WORLD_SIZE):
                lab = self.labyrinths[(x, y)]
                if y > 0:
                    for i in range(-corridor_size, corridor_size + 1):
                        lab[0][TILES_X // 2 + i] = " "
                        lab[1][TILES_X // 2 + i] = " "
                if y < WORLD_SIZE - 1:
                    for i in range(-corridor_size, corridor_size + 1):
                        lab[-1][TILES_X // 2 + i] = " "
                        lab[-2][TILES_X // 2 + i] = " "
                if x > 0:
                    for i in range(-corridor_size, corridor_size + 1):
                        lab[TILES_Y // 2 + i][0] = " "
                        lab[TILES_Y // 2 + i][1] = " "
                if x < WORLD_SIZE - 1:
                    for i in range(-corridor_size, corridor_size + 1):
                        lab[TILES_Y // 2 + i][-1] = " "
                        lab[TILES_Y // 2 + i][-2] = " "

    def choose_exit_tile(self):
        free_tiles = [(col, row) for row in range(1, TILES_Y - 1) for col in range(1, TILES_X - 1) if
                      self.lab_exit[row][col] == " "]
        return random.choice(free_tiles) if free_tiles else None

    def draw(self, surface, cell_x, cell_y):
        current_lab = self.labyrinths[(cell_x, cell_y)]
        for row in range(TILES_Y):
            for col in range(TILES_X):
                surface.blit(textures.floor, (col * TILE_SIZE, row * TILE_SIZE))
                if current_lab[row][col] == "#":
                    surface.blit(textures.wall, (col * TILE_SIZE, row * TILE_SIZE))
        if (cell_x, cell_y) == self.exit_cell and self.exit_tile:
            ex, ey = self.exit_tile
            surface.blit(textures.finish, (ex * TILE_SIZE, ey * TILE_SIZE))


labyrinth = Labyrinth()


# --- Колізія ---
def can_move(x, y):
    current_lab = labyrinth.labyrinths[(cell_x, cell_y)]
    corners = [
        (x // TILE_SIZE, y // TILE_SIZE),
        ((x + TILE_SIZE - 1) // TILE_SIZE, y // TILE_SIZE),
        (x // TILE_SIZE, (y + TILE_SIZE - 1) // TILE_SIZE),
        ((x + TILE_SIZE - 1) // TILE_SIZE, (y + TILE_SIZE - 1) // TILE_SIZE)
    ]
    for cx, cy in corners:
        if 0 <= cy < len(current_lab) and 0 <= cx < len(current_lab[0]):
            if current_lab[cy][cx] == "#":
                return False
    return True


# --- Меню ---
def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect(center=(x, y))
    surface.blit(text_obj, text_rect)


def main_menu():
    font_big = pygame.font.Font(None, 70)
    font_small = pygame.font.Font(None, 40)
    WHITE, GRAY, LIGHT_GRAY, BLACK = (255, 255, 255), (100, 100, 100), (160, 160, 160), (10, 10, 10)
    while True:
        screen.fill(BLACK)
        draw_text("Лабіринт пригод", font_big, WHITE, screen, WIDTH // 2, 180)
        mouse_pos = pygame.mouse.get_pos()
        start_button = pygame.Rect(WIDTH // 2 - 100, 300, 200, 60)
        quit_button = pygame.Rect(WIDTH // 2 - 100, 400, 200, 60)
        pygame.draw.rect(screen, LIGHT_GRAY if start_button.collidepoint(mouse_pos) else GRAY, start_button,
                         border_radius=10)
        pygame.draw.rect(screen, LIGHT_GRAY if quit_button.collidepoint(mouse_pos) else GRAY, quit_button,
                         border_radius=10)
        draw_text("Почати гру", font_small, WHITE, screen, WIDTH // 2, 330)
        draw_text("Вихід", font_small, WHITE, screen, WIDTH // 2, 430)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sounds.play_choose()
                pygame.quit();
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos):
                    sounds.play_choose();
                    return
                if quit_button.collidepoint(event.pos):
                    pygame.quit();
                    sys.exit()
        pygame.display.flip()

def end_game_menu():
    font_big = pygame.font.Font(None, 70)
    font_small = pygame.font.Font(None, 40)
    WHITE, GRAY, LIGHT_GRAY, BLACK = (255,255,255), (100,100,100), (160,160,160), (10,10,10)

    while True:
        screen.fill(BLACK)
        draw_text("Вихід знайдено!", font_big, WHITE, screen, WIDTH//2, 150)
        draw_text("Що бажаєте зробити?", font_small, WHITE, screen, WIDTH//2, 250)

        mouse_pos = pygame.mouse.get_pos()
        restart_button = pygame.Rect(WIDTH//2-120, 350, 240, 60)
        quit_button = pygame.Rect(WIDTH//2-120, 450, 240, 60)

        pygame.draw.rect(screen, LIGHT_GRAY if restart_button.collidepoint(mouse_pos) else GRAY, restart_button, border_radius=10)
        pygame.draw.rect(screen, LIGHT_GRAY if quit_button.collidepoint(mouse_pos) else GRAY, quit_button, border_radius=10)

        draw_text("Почати заново", font_small, WHITE, screen, WIDTH//2, 380)
        draw_text("Вийти з гри", font_small, WHITE, screen, WIDTH//2, 480)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button.collidepoint(event.pos):
                    sounds.play_choose()
                    return "restart"
                if quit_button.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        pygame.display.flip()


# --- Ініціалізація ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Лабіринт")
main_menu()
sounds.play_background()

# --- Основний цикл гри ---
cell_x, cell_y = 0, 0
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    player.move(keys, can_move)

    # --- Перехід між кімнатами ---
    door_offset = TILE_SIZE // 2
    if player.y < door_offset and labyrinth.labyrinths[(cell_x, cell_y)][0][TILES_X // 2] == " ":
        if cell_y > 0: cell_y -= 1; player.y = HEIGHT - TILE_SIZE * 2
    elif player.y > HEIGHT - TILE_SIZE and labyrinth.labyrinths[(cell_x, cell_y)][-1][TILES_X // 2] == " ":
        if cell_y < WORLD_SIZE - 1: cell_y += 1; player.y = TILE_SIZE
    elif player.x < door_offset and labyrinth.labyrinths[(cell_x, cell_y)][TILES_Y // 2][0] == " ":
        if cell_x > 0: cell_x -= 1; player.x = WIDTH - TILE_SIZE * 2
    elif player.x > WIDTH - TILE_SIZE and labyrinth.labyrinths[(cell_x, cell_y)][TILES_Y // 2][-1] == " ":
        if cell_x < WORLD_SIZE - 1: cell_x += 1; player.x = TILE_SIZE

    # --- Малювання ---
    screen.fill((20, 20, 20))
    labyrinth.draw(screen, cell_x, cell_y)
    player.draw(screen)

    # --- Перевірка виграшу ---
    if (cell_x, cell_y) == labyrinth.exit_cell:
        px, py = player.x // TILE_SIZE, player.y // TILE_SIZE
        if (px, py) == labyrinth.exit_tile:
            sounds.stop_background()
            sounds.play_win()
            result = end_game_menu()
            if result == "restart":
                # Перезапускаємо гру, скидаємо всі змінні
                cell_x, cell_y = 0, 0
                player.x, player.y = TILE_SIZE, TILE_SIZE
                labyrinth = Labyrinth()
                sounds.play_background()
                continue

    pygame.display.flip()

pygame.quit()
