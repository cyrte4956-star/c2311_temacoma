import os

APP_NAME = "Device Monitor"
APP_VERSION = "1.0.0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

DB_PATH = os.path.join(DATA_DIR, "device_monitor.db")

UPDATE_INTERVAL = 1000
BATTERY_SCAN_INTERVAL = 15000

DEFAULT_VIRTUAL_CHARGE = 100.0

# Расход виртуального заряда за час
MOUSE_DRAIN_PER_HOUR = 2.0
KEYBOARD_DRAIN_PER_HOUR = 1.0

# Дополнительный расход за событие
MOUSE_CLICK_DRAIN = 0.002
KEYBOARD_PRESS_DRAIN = 0.0005

LOW_BATTERY_LEVEL = 20

os.makedirs(DATA_DIR, exist_ok=True)