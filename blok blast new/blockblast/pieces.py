"""Визуальное состояние фигуры: лоток, перетаскивание, полёт."""
import math

from . import config as C
from . import render
from .session import PieceData
from .shapes import shape_size
from .utils import ease_out_back, smooth


class Piece:
    def __init__(self, data: PieceData, slot: int, delay: float = 0.0) -> None:
        self.data = data
        self.slot = slot
        self.rows, self.cols = shape_size(data.cells)
        self.home = (C.SLOT_CENTERS[slot], C.TRAY_Y)
        self.x, self.y = float(self.home[0]), self.home[1] + 70.0
        self.cell = float(C.TRAY_CELL)
        self.age = -delay  # анимация появления
        self.dragging = False
        self.target = self.home
        self.flight: tuple[int, int] | None = None  # (row, col) посадки

    def hit(self, pos) -> bool:
        return (abs(pos[0] - self.home[0]) <= C.SLOT_WIDTH / 2
                and abs(pos[1] - self.home[1]) <= 75 and self.age > 0.1)

    def drag_to(self, mouse) -> None:
        height = self.rows * C.PITCH
        self.target = (mouse[0], mouse[1] - C.DRAG_LIFT - height / 2)

    def origin_cell(self) -> tuple[int, int]:
        """Клетка поля, ближайшая к левому верхнему углу перетаскиваемой фигуры."""
        left = self.target[0] - (self.cols * C.PITCH - C.GAP) / 2
        top = self.target[1] - (self.rows * C.PITCH - C.GAP) / 2
        return (math.floor((top - C.BOARD_Y) / C.PITCH + 0.5),
                math.floor((left - C.BOARD_X) / C.PITCH + 0.5))

    def land(self, row: int, col: int) -> None:
        self.dragging = False
        self.flight = (row, col)
        self.target = (C.BOARD_X + col * C.PITCH + (self.cols * C.PITCH - C.GAP) / 2,
                       C.BOARD_Y + row * C.PITCH + (self.rows * C.PITCH - C.GAP) / 2)

    def go_home(self) -> None:
        self.dragging = False
        self.flight = None
        self.target = self.home

    @property
    def landed(self) -> bool:
        return (self.flight is not None and abs(self.x - self.target[0]) < 2.5
                and abs(self.y - self.target[1]) < 2.5)

    def update(self, dt: float) -> None:
        self.age += dt
        speed = 28 if self.dragging else 34 if self.flight else 14
        self.x = smooth(self.x, self.target[0], speed, dt)
        self.y = smooth(self.y, self.target[1], speed, dt)
        goal = C.CELL * 1.04 if self.dragging else C.CELL if self.flight else C.TRAY_CELL
        self.cell = smooth(self.cell, goal, 18, dt)

    def draw(self, target, usable: bool = True) -> None:
        if self.age < 0:
            return
        appear = ease_out_back(self.age / 0.4)
        cell = self.cell * appear
        pitch = cell * C.PITCH / C.CELL
        left = self.x - (self.cols * pitch - (pitch - cell)) / 2 + cell / 2
        top = self.y - (self.rows * pitch - (pitch - cell)) / 2 + cell / 2
        color = C.BLOCK_COLORS[self.data.color]
        if self.dragging:
            shade = render.rounded((round(cell), round(cell)), (0, 0, 0, 80), int(cell * 0.2))
            for r, c in self.data.cells:
                target.blit(shade, shade.get_rect(center=(left + c * pitch + 8, top + r * pitch + 16)))
        for r, c in self.data.cells:
            render.block(target, color, (left + c * pitch, top + r * pitch), cell,
                         alpha=1.0 if usable else 0.35, shadow=not self.dragging)
