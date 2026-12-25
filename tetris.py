import random
import sys
import pygame
import asyncio

COLS, ROWS = 10, 20
CELL = 30
SIDE_PANEL = 180
WIDTH = COLS * CELL + SIDE_PANEL
HEIGHT = ROWS * CELL
FPS = 60

BG_COLOR = (18,20,28)
GRID_COLOR = (18,40,54)
TEXT_COLOR = (235,240,250)

SHAPES = {
    "I": ([(0, 1), (1, 1), (2, 1), (3, 1)], (0, 240, 240)),
    "O": ([(1, 0), (2, 0), (1, 1), (2, 1)], (240, 220, 0)),
    "T": ([(1, 0), (0, 1), (1, 1), (2, 1)], (160, 0, 240)),
    "S": ([(1, 0), (2, 0), (0, 1), (1, 1)], (0, 230, 110)),
    "Z": ([(0, 0), (1, 0), (1, 1), (2, 1)], (235, 50, 70)),
    "J": ([(0, 0), (0, 1), (1, 1), (2, 1)], (50, 100, 240)),
    "L": ([(2, 0), (0, 1), (1, 1), (2, 1)], (245, 140, 20)),
}

LINE_SCORES = {0: 0, 1: 100, 2: 300, 3:500, 4:800}

class Piece:
    def __init__(self, kind=None):
        self.kind = kind or random.choice(list(SHAPES.keys()))
        cells, self.color = SHAPES[self.kind]
        self.cells = list(cells)
        self.x = COLS // 2 - 2
        self.y = 0

    def rotated_cells(self):
        return [(3 - y, x) for x, y in self.cells]

def create_grid():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]

def valid_position(grid, cells, offset_x, offset_y):
    for cx, cy in cells:
        x = offset_x + cx
        y = offset_y + cy
        if x < 0 or x >= COLS or y >= ROWS:
            return False
        if y >= 0 and grid[y][x] is not None:
            return False
    return True

def lock_piece(grid, piece):
    for cx, cy in piece.cells:
        x = piece.x + cx
        y = piece.y + cy
        if 0 <= y < ROWS and 0 <= x < COLS:
            grid[y][x] = piece.color

def clear_lines(grid):
    remaining = [row for row in grid if any(cell is None for cell in row)]
    cleared = ROWS - len(remaining)
    for _ in range(cleared):
        remaining.insert(0, [None for _ in range(COLS)])
    return remaining, cleared

def draw_cell(surface, x, y, color):
    rect = pygame.Rect(x * CELL, y * CELL, CELL, CELL)
    pygame.draw.rect(surface, color, rect)
    pygame.draw.rect(surface, BG_COLOR, rect, 1)

def draw_game(surface, font, grid, current, next_piece, score, lines, game_over):
    surface.fill(BG_COLOR)

    for y in range(ROWS):
        for x in range(COLS):
            pygame.draw.rect(surface, GRID_COLOR, (x * CELL, y * CELL, CELL, CELL), 1)
            if grid[y][x] is not None:
                draw_cell(surface, x, y, grid[y][x])

    for cx, cy in current.cells:
        px, py = current.x + cx, current.y + cy
        if py >= 0:
            draw_cell(surface, px, py, current.color)

    panel_x = COLS * CELL + 16
    surface.blit(font.render(f"Puntos: {score}", True, TEXT_COLOR), (panel_x, 24))
    surface.blit(font.render(f"Líneas: {lines}", True, TEXT_COLOR), (panel_x, 60))
    surface.blit(font.render(f"Siguiente:", True, TEXT_COLOR), (panel_x, 115))

    for cx, cy in next_piece.cells:
        rect = pygame.Rect(panel_x + cx * 22, 155 + cy * 22, 22, 22)
        pygame.draw.rect(surface, next_piece.color, rect)
        pygame.draw.rect(surface, BG_COLOR, rect, 1)

    if game_over:
        overlay = font.render("GAME OVER - R", True, (255, 90, 90))
        surface.blit(overlay, (panel_x - 6, HEIGHT - 60))

    pygame.display.flip()

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris - Python")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("console", 22)

    def reset():
        return create_grid(), Piece(), Piece(), 0, 0, False, 0.0

    grid, current, next_piece, score, lines, game_over, fall_timer = reset()

    while True:
        dt = clock.tick(FPS) / 1000.0
        fall_speed = max(0.12, 0.65 - (lines // 10) * 0.06)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_r:
                    grid, current, next_piece, score, lines, game_over, fall_timer = reset()
                elif not game_over:
                    if event.key == pygame.K_LEFT and valid_position(grid, current.cells, current.x - 1, current.y):
                        current.x -= 1
                    elif event.key == pygame.K_RIGHT and valid_position(grid, current.cells, current.x + 1, current.y):
                        current.x += 1
                    elif event.key == pygame.K_DOWN and valid_position(grid, current.cells, current.x, current.y + 1):
                        current.y += 1
                        score += 1
                    elif event.key == pygame.K_UP:
                        rot = current.rotated_cells()
                        for kick in (0, -1, 1, -2, 2):
                            if valid_position(grid, rot, current.x + kick, current.y):
                                current.cells = rot
                                current.x += kick
                                break
                    elif event.key == pygame.K_SPACE:
                        while valid_position(grid, current.cells, current.x, current.y + 1):
                            current.y += 1
                            score += 2
                        fall_timer = fall_speed

        if not game_over:
            fall_timer += dt
            if fall_timer >= fall_speed:
                fall_timer = 0.0
                if valid_position(grid, current.cells, current.x, current.y + 1):
                    current.y += 1
                else:
                    lock_piece(grid, current)
                    grid, cleared = clear_lines(grid)
                    lines += cleared
                    score += LINE_SCORES[cleared]
                    current = next_piece
                    next_piece = Piece()
                    if not valid_position(grid, current.cells, current.x, current.y):
                        game_over = True

        draw_game(screen,font, grid, current, next_piece, score, lines, game_over)

if __name__ == "__main__":
    main()