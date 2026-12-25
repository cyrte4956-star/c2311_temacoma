"""Отрисовка поля и анимации клеток: появление, пружина, очистка, вспышки."""
import math
from dataclasses import dataclass

import pygame

from . import config as C
from . import render
from .board import Board
from .effects import Particles, Shake
from .utils import clamp, ease_out_back, ease_out_cubic, smooth

PAD = 12
POP_TIME = 0.36
VANISH_TIME = 0.3


def cell_center(row: float, col: float) -> tuple[float, float]:
    return C.BOARD_X + col * C.PITCH + C.CELL / 2, C.BOARD_Y + row * C.PITCH + C.CELL / 2


@dataclass
class Dying:
    color: int
    delay: float
    age: float = 0.0
    burst: bool = False


@dataclass
class Spring:
    """Смещение соседнего блока после удара — затухающая пружина."""
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0

    def update(self, dt: float) -> None:
        self.vx += (-420 * self.x - 18 * self.vx) * dt
        self.vy += (-420 * self.y - 18 * self.vy) * dt
        self.x += self.vx * dt
        self.y += self.vy * dt


class BoardView:
    def __init__(self, particles: Particles, shake: Shake) -> None:
        self.particles = particles
        self.shake = shake
        self.pops: dict[tuple[int, int], float] = {}
        self.dying: dict[tuple[int, int], Dying] = {}
        self.springs: dict[tuple[int, int], Spring] = {}
        self.beams: list[list] = []  # [прямоугольник, возраст]
        self.flash = 0.0
        self.time = 0.0

    def on_place(self, board: Board, placed: list[tuple[int, int]]) -> None:
        mid_r = sum(r for r, _ in placed) / len(placed)
        mid_c = sum(c for _, c in placed) / len(placed)
        for cell in placed:
            old = self.dying.pop(cell, None)
            if old:
                self.particles.burst(cell_center(*cell), C.BLOCK_COLORS[old.color], 5)
            # волна: дальние от центра фигуры клетки появляются чуть позже
            self.pops[cell] = -math.dist(cell, (mid_r, mid_c)) * 0.035
        for r in range(C.GRID):
            for c in range(C.GRID):
                if board.grid[r][c] is None or (r, c) in placed:
                    continue
                near = min(placed, key=lambda p: math.dist(p, (r, c)))
                dist = math.dist(near, (r, c))
                if dist < 1.5:
                    self.springs[(r, c)] = Spring(vx=(c - near[1]) / dist * 90, vy=(r - near[0]) / dist * 90)
        self.shake.kick(3.0)

    def on_clear(self, removed: dict, rows: list[int], cols: list[int], placed: list) -> None:
        for (r, c), color in removed.items():
            # диагональная «лесенка»: по строке слева направо, по столбцу сверху вниз
            order = c if r in rows else r
            self.dying[(r, c)] = Dying(color, 0.26 + order * 0.045)
            self.springs.pop((r, c), None)
        for r in rows:
            self.beams.append([pygame.Rect(C.BOARD_X - 6, C.BOARD_Y + r * C.PITCH, C.BOARD_SIZE + 12, C.CELL), -0.26])
        for c in cols:
            self.beams.append([pygame.Rect(C.BOARD_X + c * C.PITCH, C.BOARD_Y - 6, C.CELL, C.BOARD_SIZE + 12), -0.26])
        self.flash = 1.0
        self.shake.kick(4.0 + 1.5 * (len(rows) + len(cols)))

    @property
    def busy(self) -> bool:
        return bool(self.dying or self.pops)

    def update(self, dt: float) -> None:
        self.time += dt
        self.flash = smooth(self.flash, 0.0, 6, dt)
        self.pops = {k: v + dt for k, v in self.pops.items() if v + dt < POP_TIME}
        for cell, d in list(self.dying.items()):
            d.age += dt
            if d.age >= d.delay and not d.burst:
                d.burst = True
                self.particles.burst(cell_center(*cell), C.BLOCK_COLORS[d.color], 9)
            if d.age >= d.delay + VANISH_TIME:
                del self.dying[cell]
        for cell, spring in list(self.springs.items()):
            spring.update(dt)
            if abs(spring.x) + abs(spring.y) < 0.1 and abs(spring.vx) + abs(spring.vy) < 2:
                del self.springs[cell]
        for beam in self.beams:
            beam[1] += dt
        self.beams = [b for b in self.beams if b[1] < 0.55]

    def draw(self, target, board: Board, preview=None, hints=()) -> None:
        """preview = (cells, color, valid, rows, cols) для фигуры под курсором."""
        ox, oy = self.shake.offset
        frame = pygame.Rect(C.BOARD_X - PAD, C.BOARD_Y - PAD, C.BOARD_SIZE + PAD * 2, C.BOARD_SIZE + PAD * 2)
        render.panel(target, frame.move(ox, oy))
        empty = render.rounded((C.CELL, C.CELL), C.EMPTY, 12)
        for r in range(C.GRID):
            for c in range(C.GRID):
                x, y = cell_center(r, c)
                target.blit(empty, empty.get_rect(center=(x + ox, y + oy)))
        pulse = 0.5 + 0.5 * math.sin(self.time * 5)
        for r, c in hints:
            x, y = cell_center(r, c)
            mark = render.rounded((C.CELL - 8, C.CELL - 8), (255, 255, 255, int(20 + 50 * pulse)), 10, 2)
            target.blit(mark, mark.get_rect(center=(x + ox, y + oy)))

        cells, color_index, valid, rows, cols = preview or ((), 0, False, (), ())
        color = C.BLOCK_COLORS[color_index]
        for r in range(C.GRID):
            for c in range(C.GRID):
                value = board.grid[r][c]
                if value is None:
                    continue
                x, y = cell_center(r, c)
                size, white = C.CELL, 0.0
                age = self.pops.get((r, c))
                if age is not None:
                    t = clamp(age / POP_TIME)
                    size = C.CELL * (0.8 + 0.2 * ease_out_back(t))
                    y -= math.sin(t * math.pi) * 7 * (1 - t * 0.5)
                    white = (1 - t) * 0.45
                spring = self.springs.get((r, c))
                if spring:
                    x, y = x + spring.x, y + spring.y
                if valid and (r in rows or c in cols):  # эта линия очистится
                    value_color, white = color, 0.12 + 0.2 * pulse
                else:
                    value_color = C.BLOCK_COLORS[value]
                render.block(target, value_color, (x + ox, y + oy), size, white=white)

        for (r, c), d in self.dying.items():
            x, y = cell_center(r, c)
            if d.age < d.delay:
                size, alpha, white = C.CELL, 1.0, clamp(d.age / d.delay) * 0.6
            else:
                t = clamp((d.age - d.delay) / VANISH_TIME)
                size = C.CELL * (1 + 0.18 * math.sin(t * math.pi)) * (1 - t ** 2)
                alpha, white = 1 - t * 0.6, 0.9 - t * 0.5
            render.block(target, C.BLOCK_COLORS[d.color], (x + ox, y + oy), size, alpha, False, white)

        for r, c in cells:
            if 0 <= r < C.GRID and 0 <= c < C.GRID:
                x, y = cell_center(r, c)
                tint = color if valid else C.RED
                ghost = render.rounded((C.CELL, C.CELL), (*tint, 105 if valid else 120), 12)
                edge = render.rounded((C.CELL, C.CELL), (*(C.GREEN if valid else C.RED), 230), 12, 3)
                rect = ghost.get_rect(center=(x + ox, y + oy))
                target.blit(ghost, rect)
                target.blit(edge, rect)

        for rect, age in self.beams:
            if age >= 0:
                t = age / 0.55
                grow = int(10 * ease_out_cubic(t))
                beam = render.rounded(rect.size, (255, 255, 255, 255), 14).copy()
                beam.set_alpha(int(150 * (1 - t) ** 2))
                big = pygame.transform.scale(beam, (rect.w + grow, rect.h + grow))
                target.blit(big, big.get_rect(center=(rect.centerx + ox, rect.centery + oy)))
        if self.flash > 0.02:
            light = render.rounded(frame.size, (170, 190, 255, 255), 18).copy()
            light.set_alpha(int(70 * self.flash))
            target.blit(light, frame.move(ox, oy))
