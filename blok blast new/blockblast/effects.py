"""Частицы, всплывающий текст, тряска и баннер комбо."""
import math
import random
from dataclasses import dataclass

import pygame

from . import config as C
from . import render
from .utils import clamp, ease_out_back, ease_out_cubic, mix, smooth


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    size: float
    color: tuple
    life: float
    age: float = 0.0


class Particles:
    LIMIT = 500

    def __init__(self) -> None:
        self.items: list[Particle] = []
        self.enabled = True

    def burst(self, pos, color, count: int, speed: float = 240) -> None:
        if not self.enabled:
            return
        for _ in range(min(count, self.LIMIT - len(self.items))):
            angle = random.uniform(0, math.tau)
            v = random.uniform(0.25, 1.0) * speed
            self.items.append(Particle(
                pos[0] + random.uniform(-12, 12), pos[1] + random.uniform(-12, 12),
                math.cos(angle) * v, math.sin(angle) * v - 70,
                random.uniform(4, 10), mix(color, C.WHITE, random.uniform(0, 0.45)),
                random.uniform(0.4, 0.9)))

    def update(self, dt: float) -> None:
        drag = math.exp(-2.0 * dt)
        for p in self.items:
            p.age += dt
            p.vx *= drag
            p.vy = p.vy * drag + 520 * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
        self.items = [p for p in self.items if p.age < p.life]

    def draw(self, target) -> None:
        for p in self.items:
            size = p.size * (1 - p.age / p.life)
            if size >= 1:
                pygame.draw.rect(target, p.color, (p.x - size / 2, p.y - size / 2, size, size),
                                 border_radius=int(size / 3))


class Shake:
    """Мягкая затухающая тряска."""

    def __init__(self) -> None:
        self.power = 0.0
        self.time = 0.0
        self.enabled = True

    def kick(self, power: float) -> None:
        self.power = min(8.0, max(self.power, power))

    def update(self, dt: float) -> None:
        self.time += dt
        self.power = smooth(self.power, 0.0, 9, dt)

    @property
    def offset(self) -> tuple[int, int]:
        if not self.enabled or self.power < 0.2:
            return 0, 0
        return (round(math.sin(self.time * 63) * self.power),
                round(math.cos(self.time * 51) * self.power * 0.8))


class FloatingText:
    DURATION = 1.2

    def __init__(self, value: str, pos, color, size: int = 34, delay: float = 0.0) -> None:
        self.value, self.pos, self.color, self.size = value, pos, color, size
        self.age = -delay

    @property
    def done(self) -> bool:
        return self.age >= self.DURATION

    def draw(self, target) -> None:
        if self.age < 0:
            return
        t = self.age / self.DURATION
        y = self.pos[1] - 80 * ease_out_cubic(t)
        alpha = clamp((1 - t) * 2.2)
        scale = 0.6 + 0.4 * ease_out_back(self.age / 0.3)
        render.text(target, self.value, self.size, (20, 20, 50), (self.pos[0] + 2, y + 3),
                    alpha=alpha, scale=scale)
        render.text(target, self.value, self.size, self.color, (self.pos[0], y), alpha=alpha, scale=scale)


class ComboBanner:
    DURATION = 1.4

    def __init__(self) -> None:
        self.combo = 0
        self.shown = 0.0
        self.age = self.DURATION

    def show(self, combo: int) -> None:
        self.combo = combo
        self.shown = max(0, combo - 1)
        self.age = 0.0

    def update(self, dt: float) -> None:
        self.age = min(self.DURATION, self.age + dt)
        self.shown = smooth(self.shown, self.combo, 9, dt)

    @staticmethod
    def color_for(combo: int) -> tuple:
        return C.COMBO_COLORS[min(max(combo, 1), len(C.COMBO_COLORS)) - 1]

    def draw(self, target, center) -> None:
        if self.age >= self.DURATION:
            return
        color = self.color_for(self.combo)
        alpha = clamp((self.DURATION - self.age) / 0.35)
        scale = 0.4 + 0.6 * ease_out_back(self.age / 0.35)
        halo = render.glow(color, 190).copy()
        halo.set_alpha(int(255 * alpha))
        target.blit(halo, halo.get_rect(center=center))
        for dx, dy, col in ((3, 5, (15, 15, 40)), (0, 0, color)):
            render.text(target, "COMBO!", 68, col, (center[0] + dx, center[1] - 30 + dy),
                        alpha=alpha, scale=scale)
            pulse = 1 + 0.18 * max(0.0, 1 - abs(self.age - 0.3) / 0.2)
            render.text(target, f"x{max(1, round(self.shown))}", 56, col,
                        (center[0] + dx, center[1] + 42 + dy), alpha=alpha, scale=scale * pulse)
