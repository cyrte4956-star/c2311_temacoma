"""Логика игрового поля 8×8 (без графики)."""
from . import config as C
from .shapes import Cells, shape_size


class Board:
    def __init__(self) -> None:
        self.grid: list[list[int | None]] = [[None] * C.GRID for _ in range(C.GRID)]

    def can_place(self, cells: Cells, row: int, col: int) -> bool:
        return all(0 <= row + r < C.GRID and 0 <= col + c < C.GRID
                   and self.grid[row + r][col + c] is None for r, c in cells)

    def valid_positions(self, cells: Cells) -> list[tuple[int, int]]:
        h, w = shape_size(cells)
        return [(r, c) for r in range(C.GRID - h + 1) for c in range(C.GRID - w + 1)
                if self.can_place(cells, r, c)]

    def place(self, cells: Cells, row: int, col: int, color: int) -> list[tuple[int, int]]:
        placed = [(row + r, col + c) for r, c in cells]
        for r, c in placed:
            self.grid[r][c] = color
        return placed

    def full_lines(self, extra: set[tuple[int, int]] | None = None) -> tuple[list[int], list[int]]:
        """Заполненные строки и столбцы; extra — клетки «как будто занятые»."""
        extra = extra or set()

        def filled(r: int, c: int) -> bool:
            return self.grid[r][c] is not None or (r, c) in extra

        rows = [r for r in range(C.GRID) if all(filled(r, c) for c in range(C.GRID))]
        cols = [c for c in range(C.GRID) if all(filled(r, c) for r in range(C.GRID))]
        return rows, cols

    def clear_lines(self, rows: list[int], cols: list[int]) -> dict[tuple[int, int], int]:
        """Удаляет линии. Клетка на пересечении попадает в результат один раз."""
        targets = {(r, c) for r in rows for c in range(C.GRID)}
        targets |= {(r, c) for c in cols for r in range(C.GRID)}
        removed: dict[tuple[int, int], int] = {}
        for r, c in targets:
            color = self.grid[r][c]
            if color is not None:
                removed[(r, c)] = color
                self.grid[r][c] = None
        return removed

    def is_empty(self) -> bool:
        return all(v is None for row in self.grid for v in row)
