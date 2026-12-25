"""Звуки синтезируются в коде; файлы из assets/sounds заменяют их при наличии."""
import math
import random
from array import array

import pygame

from . import config as C

RATE = 44100


def _tone(freq: float, ms: int, volume: float = 0.4, end: float | None = None, noise: float = 0.0) -> array:
    count = int(RATE * ms / 1000)
    samples = array("h")
    phase = 0.0
    for i in range(count):
        t = i / count
        phase += 2 * math.pi * (freq + ((end or freq) - freq) * t) / RATE
        envelope = min(1.0, i / (RATE * 0.004)) * (1 - t) ** 2
        value = math.sin(phase) * (1 - noise) + random.uniform(-1, 1) * noise
        samples.append(int(32767 * volume * envelope * value))
    return samples


def _sequence(*parts: array) -> array:
    result = array("h")
    for part in parts:
        result.extend(part)
    return result


class Audio:
    def __init__(self, storage) -> None:
        self.storage = storage
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            pygame.mixer.init(RATE, -16, 1, 512, allowedchanges=0)
            pygame.mixer.set_num_channels(16)
            self._build()
        except (pygame.error, OSError) as error:
            print(f"Звук отключён: {error}")
            self.sounds.clear()

    def _build(self) -> None:
        recipes = {
            "place": lambda: _tone(210, 120, 0.6, 90, 0.08),
            "pick": lambda: _tone(420, 70, 0.3, 640),
            "move": lambda: _tone(720, 28, 0.10),
            "back": lambda: _tone(300, 130, 0.3, 160),
            "clear": lambda: _sequence(_tone(523, 70), _tone(659, 70), _tone(784, 220)),
            "combo": lambda: _sequence(_tone(784, 60), _tone(988, 60), _tone(1175, 60), _tone(1568, 260)),
            "over": lambda: _sequence(_tone(392, 190), _tone(330, 190), _tone(262, 190), _tone(196, 450)),
            "click": lambda: _tone(600, 55, 0.35, 450),
        }
        for name, make in recipes.items():
            sound = None
            for ext in ("wav", "ogg"):
                path = C.SOUND_DIR / f"{name}.{ext}"
                if path.is_file():
                    try:
                        sound = pygame.mixer.Sound(str(path))
                        break
                    except pygame.error as error:
                        print(f"Не удалось загрузить {path.name}: {error}")
            self.sounds[name] = sound or pygame.mixer.Sound(buffer=make().tobytes())

    def play(self, name: str) -> None:
        sound = self.sounds.get(name)
        if sound and self.storage["sound"]:
            sound.set_volume(self.storage["volume"])
            sound.play()
