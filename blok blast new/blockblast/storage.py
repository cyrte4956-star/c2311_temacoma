"""Статистика и настройки в JSON."""
import json
import os

from . import config as C

DEFAULTS = {
    "best_score": 0, "games_played": 0, "lines_cleared": 0, "max_combo": 0,
    "blocks_placed": 0, "sound": True, "volume": 0.7, "shake": True, "particles": True,
}


class Storage:
    def __init__(self, path=C.SAVE_FILE) -> None:
        self.path = path
        self.data = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return  # файла нет или он повреждён — значения по умолчанию
        if not isinstance(raw, dict):
            return
        for key, default in DEFAULTS.items():
            value = raw.get(key, default)
            if isinstance(default, bool):
                valid = isinstance(value, bool)
            else:
                valid = isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value < 1e15
            if valid:
                self.data[key] = type(default)(value)
        self.data["volume"] = min(1.0, self.data["volume"])

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        try:
            tmp.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
            os.replace(tmp, self.path)  # атомарная замена
        except OSError as error:
            print(f"Не удалось сохранить статистику: {error}")

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value) -> None:
        self.data[key] = value

    def reset_stats(self) -> None:
        for key in ("best_score", "games_played", "lines_cleared", "max_combo", "blocks_placed"):
            self.data[key] = 0
        self.save()
