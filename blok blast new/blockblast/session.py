"""Правила одной партии: фигуры, очки, комбо, конец игры."""
import random
from dataclasses import dataclass

from . import config as C
from .board import Board
from .shapes import Cells, SHAPES, random_shape


@dataclass
class PieceData:
    cells: Cells
    color: int


@dataclass
class MoveResult:
    placed: list[tuple[int, int]]
    removed: dict[tuple[int, int], int]
    rows: list[int]
    cols: list[int]
    points: int
    combo: int
    perfect: bool
    refilled: bool

    @property
    def lines(self) -> int:
        return len(self.rows) + len(self.cols)


class Session:
    def __init__(self) -> None:
        self.board = Board()
        self.score = 0
        self.combo = 0
        self.moves = 0
        self.tray: list[PieceData | None] = []
        self.refill()

    def refill(self) -> None:
        """Три новые фигуры; если возможно, хотя бы одна помещается на поле."""
        shapes = [random_shape() for _ in range(3)]
        if not any(self.board.valid_positions(s) for s in shapes):
            fitting = [s for s in SHAPES if self.board.valid_positions(s)]
            if fitting:
                shapes[random.randrange(3)] = random.choice(fitting)
        colors = random.sample(range(len(C.BLOCK_COLORS)), 3)
        self.tray = [PieceData(s, col) for s, col in zip(shapes, colors)]

    def fits(self, index: int) -> bool:
        piece = self.tray[index]
        return piece is not None and bool(self.board.valid_positions(piece.cells))

    @property
    def game_over(self) -> bool:
        return not any(self.fits(i) for i in range(3))

    def play(self, index: int, row: int, col: int) -> MoveResult | None:
        piece = self.tray[index]
        if piece is None or not self.board.can_place(piece.cells, row, col):
            return None
        placed = self.board.place(piece.cells, row, col, piece.color)
        rows, cols = self.board.full_lines()
        removed = self.board.clear_lines(rows, cols)
        lines = len(rows) + len(cols)
        self.combo = self.combo + 1 if lines else 0
        points = len(placed) * C.POINTS_PER_CELL
        points += C.LINE_BASE * lines * (lines + 1) * max(1, self.combo)
        perfect = bool(lines) and self.board.is_empty()
        if perfect:
            points += C.PERFECT_BONUS
        self.score += points
        self.moves += 1
        self.tray[index] = None
        refilled = all(p is None for p in self.tray)
        if refilled:
            self.refill()
        return MoveResult(placed, removed, rows, cols, points, self.combo, perfect, refilled)
