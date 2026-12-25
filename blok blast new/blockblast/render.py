"""Рисование: шрифты, блоки, панели, кнопки. Поверхности кэшируются."""
from functools import lru_cache

import pygame

from . import config as C
from .utils import mix, smooth


@lru_cache(maxsize=32)
def font(size: int) -> pygame.font.Font:
    return pygame.font.SysFont("segoeui,arial,dejavusans", size, bold=True)


@lru_cache(maxsize=600)
def _text_surface(value: str, size: int, color: tuple) -> pygame.Surface:
    return font(size).render(value, True, color)


def text(target, value: str, size: int, color, pos, anchor: str = "center",
         alpha: float = 1.0, scale: float = 1.0) -> None:
    surf = _text_surface(value, size, tuple(color))
    if scale != 1.0:
        surf = pygame.transform.smoothscale_by(surf, max(0.05, scale))
    if alpha < 1.0:
        surf = surf.copy()
        surf.set_alpha(int(255 * max(0.0, alpha)))
    target.blit(surf, surf.get_rect(**{anchor: (round(pos[0]), round(pos[1]))}))


@lru_cache(maxsize=800)
def block_surface(color: tuple, size: int) -> pygame.Surface:
    """Объёмный блок: фаска, блик, скругления. Рисуется в 2× для сглаживания."""
    s = size * 2
    surf = pygame.Surface((s, s), pygame.SRCALPHA)
    radius = int(s * 0.2)
    pygame.draw.rect(surf, mix(color, (0, 0, 0), 0.38), (0, 0, s, s), border_radius=radius)
    pygame.draw.rect(surf, mix(color, (255, 255, 255), 0.28), (0, 0, s, int(s * 0.9)), border_radius=radius)
    inset = max(2, int(s * 0.07))
    face = pygame.Rect(inset, inset, s - inset * 2, int(s * 0.9) - inset * 2)
    pygame.draw.rect(surf, color, face, border_radius=int(radius * 0.75))
    gloss = pygame.Surface((s, s), pygame.SRCALPHA)
    pygame.draw.rect(gloss, (255, 255, 255, 48),
                     (face.x + inset, face.y + inset, face.w - inset * 2, face.h * 0.36),
                     border_radius=int(radius * 0.5))
    pygame.draw.ellipse(gloss, (255, 255, 255, 150),
                        (face.x + inset * 1.6, face.y + inset * 1.5, s * 0.17, s * 0.09))
    surf.blit(gloss, (0, 0))
    return pygame.transform.smoothscale(surf, (size, size))


@lru_cache(maxsize=400)
def rounded(size: tuple, color: tuple, radius: int, width: int = 0) -> pygame.Surface:
    """Скруглённый прямоугольник, цвет может быть RGBA."""
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, color, surf.get_rect(), width, border_radius=radius)
    return surf


def block(target, color, center, size: float, alpha: float = 1.0,
          shadow: bool = True, white: float = 0.0) -> None:
    size = round(size)
    if size < 2 or alpha <= 0:
        return
    rect = pygame.Rect(0, 0, size, size)
    rect.center = (round(center[0]), round(center[1]))
    radius = max(1, int(size * 0.2))
    if shadow:
        offset = max(2, size // 14)
        target.blit(rounded((size, size), (0, 0, 0, int(90 * alpha)), radius), rect.move(0, offset))
    surf = block_surface(tuple(color), size)
    if alpha < 1:
        surf = surf.copy()
        surf.set_alpha(int(255 * alpha))
    target.blit(surf, rect)
    if white > 0.02:
        level = int(min(1.0, white) * 10) * 20
        target.blit(rounded((size, size), (255, 255, 255, level), radius), rect)


@lru_cache(maxsize=64)
def glow(color: tuple, radius: int) -> pygame.Surface:
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for i in range(radius, 0, -3):
        alpha = int(34 * (1 - i / radius)) + 2
        pygame.draw.circle(surf, (*color, alpha), (radius, radius), i)
    return surf


def background() -> pygame.Surface:
    surf = pygame.Surface((C.WIDTH, C.HEIGHT))
    for y in range(C.HEIGHT):
        pygame.draw.line(surf, mix(C.BG_TOP, C.BG_BOTTOM, y / C.HEIGHT), (0, y), (C.WIDTH, y))
    for color, pos, radius in ((C.ACCENT, (60, 120), 260), ((166, 104, 240), (560, 760), 280)):
        surf.blit(glow(color, radius), (pos[0] - radius, pos[1] - radius))
    return surf


def panel(target, rect: pygame.Rect, color=C.PANEL, radius: int = 18, edge=C.PANEL_EDGE) -> None:
    target.blit(rounded(rect.size, (0, 0, 0, 80), radius), rect.move(0, 6))
    target.blit(rounded(rect.size, color, radius), rect)
    target.blit(rounded(rect.size, edge, radius, 2), rect)


class Button:
    def __init__(self, label: str, center, size, action, color=C.ACCENT, font_size: int = 24) -> None:
        self.label = label
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = center
        self.action = action
        self.color = color
        self.font_size = font_size
        self.hover = 0.0
        self.press = 0.0
        self.offset_y = 0.0

    def update(self, dt: float, mouse) -> None:
        self.hover = smooth(self.hover, 1.0 if self.rect.collidepoint(mouse) else 0.0, 14, dt)
        self.press = smooth(self.press, 0.0, 10, dt)

    def click(self, pos) -> bool:
        if not self.rect.collidepoint(pos):
            return False
        self.press = 1.0
        self.action()
        return True

    def draw(self, target) -> None:
        grow = self.hover * 6 - self.press * 8
        rect = self.rect.inflate(round(grow), round(grow * 0.5)).move(0, round(self.offset_y))
        color = mix(self.color, C.WHITE, self.hover * 0.15)
        radius = min(18, rect.h // 3)
        target.blit(rounded(rect.size, (0, 0, 0, 100), radius), rect.move(0, 5))
        target.blit(rounded(rect.size, color, radius), rect)
        target.blit(rounded((rect.w - 12, rect.h // 3), (255, 255, 255, 35), radius // 2),
                    (rect.x + 6, rect.y + 5))
        text(target, self.label, self.font_size, C.WHITE, rect.center)
