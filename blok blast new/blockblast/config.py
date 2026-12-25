"""Все константы игры в одном месте."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAVE_FILE = ROOT / "save_data.json"
SOUND_DIR = ROOT / "assets" / "sounds"

# Логический размер холста; окно масштабирует его под экран
WIDTH, HEIGHT = 600, 900
FPS = 60

GRID = 8
CELL = 60
GAP = 4
PITCH = CELL + GAP
BOARD_SIZE = GRID * CELL + (GRID - 1) * GAP
BOARD_X = (WIDTH - BOARD_SIZE) // 2
BOARD_Y = 200

TRAY_Y = 802
SLOT_WIDTH = 180
SLOT_CENTERS = (115, 300, 485)
TRAY_CELL = 28
DRAG_LIFT = 60  # насколько фигура приподнята над курсором

BG_TOP = (21, 24, 48)
BG_BOTTOM = (9, 10, 22)
PANEL = (27, 36, 72)
PANEL_EDGE = (58, 74, 140)
EMPTY = (17, 23, 50)
WHITE = (245, 247, 255)
MUTED = (139, 150, 195)
ACCENT = (108, 142, 255)
GOLD = (255, 204, 77)
RED = (255, 76, 96)
GREEN = (80, 226, 140)

BLOCK_COLORS = (
    (239, 83, 100),   # красный
    (255, 148, 54),   # оранжевый
    (250, 204, 50),   # жёлтый
    (67, 205, 116),   # зелёный
    (48, 196, 220),   # голубой
    (78, 123, 245),   # синий
    (166, 104, 240),  # фиолетовый
    (241, 100, 180),  # розовый
)

POINTS_PER_CELL = 10
LINE_BASE = 50          # бонус за n линий: LINE_BASE * n * (n + 1)
PERFECT_BONUS = 500     # за полностью очищенное поле
COMBO_COLORS = (WHITE, (96, 220, 255), GREEN, GOLD, (255, 140, 60), (255, 90, 170), (190, 120, 255))
