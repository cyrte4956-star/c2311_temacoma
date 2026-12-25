"""Каталог фигур и их случайный выбор."""
import random

Cells = tuple[tuple[int, int], ...]  # (строка, столбец)


def _parse(pattern: str) -> Cells:
    return tuple((r, c) for r, row in enumerate(pattern.split("/"))
                 for c, ch in enumerate(row) if ch == "#")


def _rotations(cells: Cells) -> list[Cells]:
    result: list[Cells] = []
    current = cells
    for _ in range(4):
        rotated = [(c, -r) for r, c in current]
        min_r = min(r for r, _ in rotated)
        min_c = min(c for _, c in rotated)
        current = tuple(sorted((r - min_r, c - min_c) for r, c in rotated))
        if current not in result:
            result.append(current)
    return result


# (рисунок, вес семейства); вес делится поровну между поворотами
_FAMILIES = (
    ("#", 3), ("##", 6), ("###", 7), ("####", 5), ("#####", 3),
    ("##/##", 7), ("###/###/###", 3), ("###/###", 4),
    ("#./##", 7),                       # маленький уголок
    ("#../###", 6), ("..#/###", 6),     # L и J
    ("#../#../###", 3),                 # большой уголок
    ("###/.#.", 6),                     # T
    ("###/.#./.#.", 2),                 # большая T
    ("##./.##", 4), (".##/##.", 4),     # Z и S
    ("#./.#", 2), ("#../.#./..#", 1),   # диагонали
    (".#./###/.#.", 1),                 # плюс
    ("#.#/###", 2),                     # U
)

SHAPES: list[Cells] = []
WEIGHTS: list[float] = []
for _pattern, _weight in _FAMILIES:
    _variants = _rotations(_parse(_pattern))
    SHAPES.extend(_variants)
    WEIGHTS.extend([_weight / len(_variants)] * len(_variants))


def random_shape() -> Cells:
    return random.choices(SHAPES, WEIGHTS)[0]


def shape_size(cells: Cells) -> tuple[int, int]:
    """(высота, ширина) фигуры в клетках."""
    return max(r for r, _ in cells) + 1, max(c for _, c in cells) + 1
