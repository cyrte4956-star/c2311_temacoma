"""Математика анимаций."""
import math


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smooth(current: float, target: float, speed: float, dt: float) -> float:
    """Экспоненциальное сглаживание, не зависящее от FPS."""
    return lerp(current, target, 1.0 - math.exp(-speed * dt))


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - clamp(t)) ** 3


def ease_out_back(t: float) -> float:
    t = clamp(t) - 1
    return 1 + 2.70158 * t ** 3 + 1.70158 * t ** 2


def mix(c1, c2, t: float) -> tuple[int, int, int]:
    return tuple(int(lerp(a, b, clamp(t))) for a, b in zip(c1, c2))
