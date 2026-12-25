"""Окно, игровой цикл, масштабирование и переходы между экранами."""
import sys

import pygame

from . import config as C
from . import render
from .audio import Audio
from .scenes import MenuScene, PlayScene, SettingsScene, StatsScene
from .storage import Storage

FADE_TIME = 0.18


class App:
    def __init__(self) -> None:
        if sys.platform == "win32":  # чёткая картинка при масштабе Windows 125–150 %
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        pygame.display.init()
        pygame.font.init()
        desktop_h = pygame.display.get_desktop_sizes()[0][1]
        scale = min(1.0, desktop_h * 0.88 / C.HEIGHT)
        self.window = pygame.display.set_mode((round(C.WIDTH * scale), round(C.HEIGHT * scale)),
                                              pygame.RESIZABLE)
        pygame.display.set_caption("Block Blast")
        self.canvas = pygame.Surface((C.WIDTH, C.HEIGHT)).convert()
        self.background = render.background().convert()
        self.clock = pygame.time.Clock()
        self.storage = Storage()
        self.audio = Audio(self.storage)
        self.mouse = (-100, -100)
        self.running = True
        self.scenes = {"menu": MenuScene(self), "play": PlayScene(self),
                       "settings": SettingsScene(self), "stats": StatsScene(self)}
        self.scene = self.scenes["menu"]
        self.scene.enter()
        self.next_scene: str | None = None
        self.fade = 1.0  # 1 — полностью затемнено

    def go(self, name: str) -> None:
        if self.next_scene is None:
            self.next_scene = name

    def viewport(self) -> pygame.Rect:
        ww, wh = self.window.get_size()
        scale = min(ww / C.WIDTH, wh / C.HEIGHT)
        rect = pygame.Rect(0, 0, max(1, round(C.WIDTH * scale)), max(1, round(C.HEIGHT * scale)))
        rect.center = (ww // 2, wh // 2)
        return rect

    def to_canvas(self, pos) -> tuple[float, float]:
        view = self.viewport()
        return ((pos[0] - view.x) * C.WIDTH / view.w, (pos[1] - view.y) * C.HEIGHT / view.h)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            else:
                pos = None
                if hasattr(event, "pos"):
                    pos = self.mouse = self.to_canvas(event.pos)
                if self.next_scene is None:
                    self.scene.handle(event, pos)

    def update(self, dt: float) -> None:
        if self.next_scene:
            self.fade = min(1.0, self.fade + dt / FADE_TIME)
            if self.fade >= 1.0:
                self.scene.leave()
                self.scene = self.scenes[self.next_scene]
                self.scene.enter()
                self.next_scene = None
        else:
            self.fade = max(0.0, self.fade - dt / FADE_TIME)
        self.scene.update(dt)

    def draw(self) -> None:
        self.canvas.blit(self.background, (0, 0))
        self.scene.draw(self.canvas)
        if self.fade > 0:
            veil = pygame.Surface((C.WIDTH, C.HEIGHT))
            veil.fill(C.BG_BOTTOM)
            veil.set_alpha(int(255 * self.fade))
            self.canvas.blit(veil, (0, 0))
        view = self.viewport()
        self.window.fill((0, 0, 0))
        if view.size == self.canvas.get_size():
            self.window.blit(self.canvas, view)
        else:
            self.window.blit(pygame.transform.smoothscale(self.canvas, view.size), view)
        pygame.display.flip()

    def run(self) -> None:
        try:
            while self.running:
                dt = min(self.clock.tick(C.FPS) / 1000, 1 / 30)
                self.handle_events()
                self.update(dt)
                self.draw()
        finally:
            self.storage.save()
            pygame.quit()
