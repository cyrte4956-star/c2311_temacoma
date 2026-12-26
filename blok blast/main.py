import pygame, random, sys, os, time
pygame.init()

WIDTH, HEIGHT = 520, 720
CELL = 40
GRID = 8
OX, OY = 60, 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Blast")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 22)
BIG = pygame.font.SysFont("arial", 48)

menu_bg = pygame.image.load("9.png").convert()
menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
game_bg = pygame.image.load("9.png").convert()
game_bg = pygame.transform.scale(game_bg, (WIDTH, HEIGHT))

COLORS = [
    ((255, 90, 90), (180, 40, 40)),
    ((90, 255, 90), (40, 180, 40)),
    ((90, 90, 255), (40, 40, 180)),
    ((255, 255, 90), (180, 180, 40)),
    ((255, 90, 255), (180, 40, 180)),
    ((90, 255, 255), (40, 180, 180))
]

BONUS_COLOR = ((255, 200, 0), (180, 120, 0))  # бонусний блок

SHAPES = [
    [[1, 1], [1, 1]], [[1, 1, 1]], [[1], [1], [1]], [[1, 1, 1, 1]],
    [[1], [1], [1], [1]], [[1, 0], [1, 1]], [[0, 1], [1, 1]],
    [[1, 1], [0, 1]], [[1, 1], [1, 0]]
]

GRID_COLOR = (70, 70, 70)
GLOW = (255, 255, 255, 80)

board = []
shapes = []
drag = None
particles = []
combo = 1
shake = 0
score = 0
level = 1
speed = 1
level_timer = 30

record_file = "record.txt"
if os.path.exists(record_file):
    with open(record_file, "r") as f:
        record = int(f.read())
else:
    record = 0


def reset_game():
    global board, shapes, score, combo, shake, level, level_timer
    board = [[None] * GRID for _ in range(GRID)]
    score = 0
    combo = 1
    shake = 0
    level = 1
    level_timer = 30
    shapes = new_shapes()


def new_shapes():
    result = []
    for i in range(min(3 + level // 500, 1000)):
        shape = random.choice(SHAPES)
        color = random.choice(COLORS)
        if random.random() < 0.1:
            color = BONUS_COLOR
        result.append({
            "shape": shape,
            "color": color,
            "home": [90 + i * 160, 560],
            "pos": [90 + i * 160, 560],
            "scale": 0.2
        })
    return result


def draw_block(x, y, c):
    pygame.draw.rect(screen, c[1], (x + 3, y + 3, CELL, CELL))
    pygame.draw.rect(screen, c[0], (x, y, CELL, CELL))
    pygame.draw.rect(screen, (255, 255, 255), (x, y, CELL, CELL), 1)


def glow(x, y):
    s = pygame.Surface((CELL + 12, CELL + 12), pygame.SRCALPHA)
    pygame.draw.ellipse(s, GLOW, (0, 0, CELL + 12, CELL + 12))
    screen.blit(s, (x - 6, y - 6))


def draw_grid(off=(0, 0)):
    ox, oy = off
    for y in range(GRID):
        for x in range(GRID):
            px = x * CELL + OX + ox
            py = y * CELL + OY + oy
            pygame.draw.rect(screen, GRID_COLOR, (px, py, CELL, CELL), 1)
            if board[y][x]:
                glow(px, py)
                draw_block(px, py, board[y][x])


def can_place(shape, gx, gy):
    for y, r in enumerate(shape):
        for x, c in enumerate(r):
            if c:
                if gx + x < 0 or gy + y < 0 or gx + x >= GRID or gy + y >= GRID:
                    return False
                if board[gy + y][gx + x]:
                    return False
    return True


def place(shape, gx, gy, color):
    global score, shake
    bonus_multiplier = 3 if color == BONUS_COLOR else 1
    for y, r in enumerate(shape):
        for x, c in enumerate(r):
            if c:
                board[gy + y][gx + x] = color
                score += 100 * combo * bonus_multiplier
                for _ in range(6):
                    particles.append([
                        OX + (gx + x) * CELL + 20,
                        OY + (gy + y) * CELL + 20,
                        random.uniform(-3, 3),
                        random.uniform(-3, 3),
                        40
                    ])
    shake = 15


def clear_lines():
    global combo, shake
    cleared = False
    for y in range(GRID):
        if all(board[y]):
            board[y] = [None] * GRID
            cleared = True
    for x in range(GRID):
        if all(board[y][x] for y in range(GRID)):
            for y in range(GRID):
                board[y][x] = None
            cleared = True
    if cleared:
        combo = min(combo + 1, 100)
        shake = 18
    else:
        combo = 1


def draw_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1
        pygame.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), 2)
        if p[4] <= 0:
            particles.remove(p)


def menu():
    while True:
        screen.blit(menu_bg, (0, 0))  # отображаем фон меню
        screen.blit(BIG.render("Block Blast", 1, (255, 255, 255)), (150, 200))
        start_text = FONT.render("Press ENTER to Start", 1, (255, 255, 255))
        exit_text = FONT.render("Press ESC to Exit", 1, (255, 255, 255))
        screen.blit(start_text, (245, 375))
        screen.blit(exit_text, (87, 375))
        pygame.display.update()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    return
                if e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


menu()
reset_game()
level_start_time = time.time()

while True:
    screen.blit(game_bg, (0, 0))  # отображаем фон игры

    off = (random.randint(-shake, shake), random.randint(-shake, shake)) if shake > 0 else (0, 0)
    if shake > 0:
        shake -= 1

    draw_grid(off)
    screen.blit(FONT.render(f"Score: {score}", 1, (255, 255, 255)), (20, 20))
    screen.blit(FONT.render(f"Combo x{combo}", 1, (255, 200, 50)), (200, 20))
    screen.blit(FONT.render(f"Level: {level}", 1, (150, 255, 150)), (400, 20))
    screen.blit(FONT.render(f"Record: {record}", 1, (150, 200, 255)), (20, 50))

    pygame.draw.rect(screen, (10, 10, 15), (0, 530, WIDTH, 190))

    for s in shapes:
        s["scale"] = min(1, s["scale"] + 0.05)
        for y, r in enumerate(s["shape"]):
            for x, c in enumerate(r):
                if c:
                    xx = s["pos"][0] + x * CELL
                    yy = s["pos"][1] + y * CELL
                    pygame.draw.rect(screen, (0, 0, 0), (xx + 6, yy + 8, CELL, CELL))
                    draw_block(xx, yy, s["color"])

    draw_particles()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN:
            mx, my = e.pos
            for s in shapes:
                sx, sy = s["pos"]
                w = len(s["shape"][0]) * CELL
                h = len(s["shape"]) * CELL
                if sx < mx < sx + w and sy < my < sy + h:
                    drag = s
        if e.type == pygame.MOUSEMOTION and drag:
            drag["pos"] = [e.pos[0] - CELL, e.pos[1] - CELL]
        if e.type == pygame.MOUSEBUTTONUP and drag:
            mx, my = e.pos
            gx = (mx - OX) // CELL
            gy = (my - OY) // CELL
            if can_place(drag["shape"], gx, gy):
                place(drag["shape"], gx, gy, drag["color"])
                clear_lines()
                shapes.remove(drag)
                if not shapes:
                    level += 1
                    level_start_time = time.time()
                    shapes = new_shapes()
            else:
                drag["pos"] = drag["home"].copy()
            drag = None

    if time.time() - level_start_time > level_timer:
        level += 1
        shapes = new_shapes()
        level_start_time = time.time()

    if score > record:
        record = score
        with open(record_file, "w") as f:
            f.write(str(record))

    pygame.display.update()
    clock.tick(60)
