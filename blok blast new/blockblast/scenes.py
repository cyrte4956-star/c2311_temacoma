"""Экраны: меню, настройки, статистика, игра (вместе с окном GAME OVER)."""
import math
import random

import pygame

from . import config as C
from . import render
from .board_view import BoardView, cell_center
from .effects import ComboBanner, FloatingText, Particles, Shake
from .pieces import Piece
from .session import Session
from .utils import clamp, ease_out_back, ease_out_cubic, smooth

BOARD_CENTER = (C.WIDTH // 2, C.BOARD_Y + C.BOARD_SIZE // 2)


class Scene:
    def __init__(self, app) -> None:
        self.app = app
        self.buttons: list[render.Button] = []
        self.time = 0.0

    def enter(self) -> None:
        self.time = 0.0

    def leave(self) -> None:
        """Вызывается при уходе с экрана."""

    def button(self, label, center, size, action, **style) -> render.Button:
        def clicked() -> None:
            self.app.audio.play("click")
            action()
        item = render.Button(label, center, size, clicked, **style)
        self.buttons.append(item)
        return item

    def update(self, dt: float) -> None:
        self.time += dt
        for b in self.buttons:
            b.update(dt, self.app.mouse)

    def handle(self, event, pos) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.click(pos):
                    break
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()

    def back(self) -> None:
        self.app.go("menu")

    def draw(self, target) -> None:
        for b in self.buttons:
            b.draw(target)


class MenuScene(Scene):
    def __init__(self, app) -> None:
        super().__init__(app)
        self.button("PLAY", (300, 470), (300, 78), lambda: app.go("play"), color=(52, 184, 112), font_size=36)
        self.button("SETTINGS", (300, 575), (300, 62), lambda: app.go("settings"))
        self.button("STATISTICS", (300, 660), (300, 62), lambda: app.go("stats"), color=(138, 96, 220))
        self.fallers = [[random.uniform(0, 600), random.uniform(-900, 900), random.uniform(18, 46),
                         random.uniform(25, 70), random.choice(C.BLOCK_COLORS)] for _ in range(18)]

    def back(self) -> None:
        self.app.running = False

    def update(self, dt: float) -> None:
        super().update(dt)
        for f in self.fallers:
            f[1] += f[3] * dt
            if f[1] > C.HEIGHT + 50:
                f[0], f[1] = random.uniform(0, 600), -50
        for i, b in enumerate(self.buttons):
            b.offset_y = (1 - ease_out_back((self.time - 0.15 - i * 0.1) / 0.55)) * 500

    def draw(self, target) -> None:
        for x, y, size, _, color in self.fallers:
            render.block(target, color, (x, y), size, alpha=0.22, shadow=False)
        for row, word in enumerate(("BLOCK", "BLAST")):
            for i, letter in enumerate(word):
                appear = ease_out_back((self.time - (row * 5 + i) * 0.05) / 0.45)
                if appear <= 0.01:
                    continue
                pos = (300 + (i - 2) * 76, 140 + row * 82 + math.sin(self.time * 2 + i * 0.7 + row) * 4)
                render.block(target, C.BLOCK_COLORS[(row * 5 + i) % 8], pos, 68 * appear)
                render.text(target, letter, 46, C.WHITE, pos, scale=appear)
        render.text(target, "ЛУЧШИЙ РЕЗУЛЬТАТ", 17, C.MUTED, (300, 335))
        render.text(target, str(self.app.storage["best_score"]), 48, C.GOLD, (300, 375))
        super().draw(target)


class SettingsScene(Scene):
    def enter(self) -> None:
        super().enter()
        self.confirm_reset = False
        self.rebuild()

    def rebuild(self) -> None:
        store = self.app.storage
        self.buttons.clear()

        def toggle(key):
            store[key] = not store[key]
            store.save()
            self.rebuild()

        def volume(step):
            store["volume"] = round(clamp(store["volume"] + step), 1)
            store.save()
            self.app.audio.play("place")
            self.rebuild()

        def reset():
            if self.confirm_reset:
                store.reset_stats()
            self.confirm_reset = not self.confirm_reset
            self.rebuild()

        for y, key, name in ((250, "sound", "Звук"), (340, "shake", "Тряска поля"), (430, "particles", "Частицы")):
            on = store[key]
            self.button(f"{name}: {'ВКЛ' if on else 'ВЫКЛ'}", (300, y), (380, 66),
                        lambda k=key: toggle(k), color=(52, 184, 112) if on else (96, 104, 140))
        self.button("−", (150, 545), (80, 66), lambda: volume(-0.1), font_size=36)
        self.button("+", (450, 545), (80, 66), lambda: volume(0.1), font_size=36)
        self.button("Точно сбросить?" if self.confirm_reset else "Сбросить статистику",
                    (300, 660), (380, 58), reset, color=(196, 70, 90), font_size=21)
        self.button("НАЗАД", (300, 790), (260, 66), self.back)

    def draw(self, target) -> None:
        render.text(target, "SETTINGS", 52, C.WHITE, (300, 120))
        render.text(target, f"Громкость {round(self.app.storage['volume'] * 100)}%", 26, C.WHITE, (300, 545))
        super().draw(target)


class StatsScene(Scene):
    def __init__(self, app) -> None:
        super().__init__(app)
        self.button("НАЗАД", (300, 790), (260, 66), self.back)

    def draw(self, target) -> None:
        render.text(target, "STATISTICS", 52, C.WHITE, (300, 120))
        rows = (("Лучший результат", "best_score"), ("Сыграно партий", "games_played"),
                ("Очищено линий", "lines_cleared"), ("Максимальное комбо", "max_combo"),
                ("Установлено блоков", "blocks_placed"))
        for i, (label, key) in enumerate(rows):
            slide = (1 - ease_out_cubic((self.time - i * 0.07) / 0.45)) * 600
            rect = pygame.Rect(60 + slide, 200 + i * 100, 480, 82)
            render.panel(target, rect)
            render.text(target, label, 22, C.MUTED, (rect.x + 24, rect.centery), "midleft")
            value = f"x{self.app.storage[key]}" if key == "max_combo" else str(self.app.storage[key])
            render.text(target, value, 32, C.GOLD, (rect.right - 24, rect.centery), "midright")
        super().draw(target)


class PlayScene(Scene):
    def __init__(self, app) -> None:
        super().__init__(app)
        self.particles = Particles()
        self.shake = Shake()
        self.menu_button = self.button("МЕНЮ", (68, 36), (100, 40), self.back,
                                       color=(56, 68, 120), font_size=17)
        self.restart_button = self.button("ЗАНОВО", (532, 36), (100, 40), self.ask_restart,
                                          color=(56, 68, 120), font_size=17)
        self.over_buttons = [
            render.Button("RESTART", (300, 560), (280, 68), self.over_restart, (52, 184, 112), 28),
            render.Button("MAIN MENU", (300, 645), (280, 62), self.over_menu, C.ACCENT, 24),
        ]
        self.new_game()

    # ---------- состояние ----------
    def new_game(self) -> None:
        self.app.storage.save()
        self.session = Session()
        self.view = BoardView(self.particles, self.shake)
        self.particles.items.clear()
        self.banner = ComboBanner()
        self.texts: list[FloatingText] = []
        self.pieces: list[Piece | None] = []
        self.drag: Piece | None = None
        self.last_snap = None
        self.shown_score = 0.0
        self.score_bump = 0.0
        self.over_time: float | None = None
        self.over_wait = 0.0
        self.record = False
        self.best_at_start = self.app.storage["best_score"]
        self.confirm_time = 0.0
        self.spawn_pieces()

    def spawn_pieces(self) -> None:
        self.pieces = [Piece(data, i, delay=0.1 * i) if data else None
                       for i, data in enumerate(self.session.tray)]

    def enter(self) -> None:
        super().enter()
        self.particles.enabled = self.app.storage["particles"]
        self.shake.enabled = self.app.storage["shake"]
        # после сброса статистики или конца партии показываем актуальные данные
        if self.over_time is not None:
            self.new_game()

    def leave(self) -> None:
        self.cancel_drag()
        self.app.storage.save()

    def ask_restart(self) -> None:
        if self.confirm_time > 0 or self.session.moves == 0:
            self.new_game()
        else:
            self.confirm_time = 2.0  # защита от случайного нажатия

    def over_restart(self) -> None:
        self.app.audio.play("click")
        self.new_game()

    def over_menu(self) -> None:
        self.app.audio.play("click")
        self.app.go("menu")

    # ---------- ввод ----------
    def cancel_drag(self) -> None:
        if self.drag:
            self.drag.go_home()
            self.drag = None

    @property
    def flying(self) -> bool:
        return any(p and p.flight for p in self.pieces)

    def handle(self, event, pos) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.new_game() if self.over_time is not None else self.ask_restart()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.drag:
                self.cancel_drag()
            else:
                self.back()
            return
        if event.type == pygame.WINDOWFOCUSLOST:
            self.cancel_drag()
            return
        if self.over_time is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.over_time > 0.6:
                for b in self.over_buttons:
                    if b.click(pos):
                        break
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self.cancel_drag()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if any(b.click(pos) for b in self.buttons) or self.drag or self.flying:
                return
            for piece in self.pieces:
                if piece and piece.hit(pos):
                    piece.dragging = True
                    piece.drag_to(pos)
                    self.drag = piece
                    self.last_snap = None
                    self.app.audio.play("pick")
                    break
        elif event.type == pygame.MOUSEMOTION and self.drag:
            self.drag.drag_to(pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drag:
            piece, self.drag = self.drag, None
            piece.drag_to(pos)
            row, col = piece.origin_cell()
            if self.session.board.can_place(piece.data.cells, row, col):
                piece.land(row, col)
            else:
                piece.go_home()
                self.app.audio.play("back")

    # ---------- ход ----------
    def apply_move(self, piece: Piece) -> None:
        first = self.session.moves == 0
        result = self.session.play(piece.slot, *piece.flight)
        self.pieces[piece.slot] = None
        if result is None:
            self.spawn_pieces()
            return
        store = self.app.storage
        store["games_played"] += int(first)
        store["blocks_placed"] += len(result.placed)
        store["lines_cleared"] += result.lines
        store["max_combo"] = max(store["max_combo"], result.combo)
        store["best_score"] = max(store["best_score"], self.session.score)
        store.save()

        self.view.on_place(self.session.board, result.placed)
        self.app.audio.play("place")
        points = [cell_center(*p) for p in result.placed]
        x = clamp(sum(p[0] for p in points) / len(points), 100, 500)
        y = sum(p[1] for p in points) / len(points)
        self.score_bump = 1.0
        if result.lines:
            self.view.on_clear(result.removed, result.rows, result.cols, result.placed)
            self.banner.show(result.combo)
            self.app.audio.play("clear")
            if result.combo > 1:
                self.app.audio.play("combo")
            if result.combo >= 3 or result.lines >= 3:
                color = ComboBanner.color_for(result.combo)
                self.particles.burst(BOARD_CENTER, color, 30 + 12 * min(result.combo, 6), 430)
            self.texts.append(FloatingText(f"+{result.points}", (x, max(y, 260) + 110), C.GOLD, 46, 0.2))
        else:
            self.texts.append(FloatingText(f"+{result.points}", (x, y), C.WHITE, 30))
        if result.perfect:
            self.texts.append(FloatingText("ЧИСТОЕ ПОЛЕ! +500", (300, 330), C.GREEN, 40, 0.5))
        if result.refilled:
            self.spawn_pieces()

    def update(self, dt: float) -> None:
        super().update(dt)
        for piece in self.pieces:
            if piece:
                piece.update(dt)
        for piece in self.pieces:
            if piece and piece.landed:
                self.apply_move(piece)
                break
        if self.drag:
            row, col = self.drag.origin_cell()
            snap = (row, col) if self.session.board.can_place(self.drag.data.cells, row, col) else None
            if snap and snap != self.last_snap:
                self.app.audio.play("move")
            self.last_snap = snap
        self.view.update(dt)
        self.shake.update(dt)
        self.particles.update(dt)
        self.banner.update(dt)
        for t in self.texts:
            t.age += dt
        self.texts = [t for t in self.texts if not t.done]
        self.shown_score = smooth(self.shown_score, self.session.score, 8, dt)
        if self.session.score - self.shown_score < 1:
            self.shown_score = float(self.session.score)
        self.score_bump = smooth(self.score_bump, 0.0, 7, dt)
        self.confirm_time = max(0.0, self.confirm_time - dt)
        self.restart_button.label = "ТОЧНО?" if self.confirm_time > 0 else "ЗАНОВО"

        if self.over_time is None:
            if self.session.game_over and not self.view.busy and not self.flying:
                self.over_wait += dt
                if self.over_wait > 0.9:
                    self.cancel_drag()
                    self.over_time = 0.0
                    self.record = self.session.score > self.best_at_start
                    self.app.storage.save()
                    self.app.audio.play("over")
        else:
            self.over_time += dt
            for b in self.over_buttons:
                b.update(dt, self.app.mouse)

    # ---------- отрисовка ----------
    def preview(self):
        if not self.drag:
            return None
        row, col = self.drag.origin_cell()
        cells = [(row + r, col + c) for r, c in self.drag.data.cells]
        if not any(0 <= r < C.GRID and 0 <= c < C.GRID for r, c in cells):
            return None
        valid = self.session.board.can_place(self.drag.data.cells, row, col)
        rows, cols = self.session.board.full_lines(set(cells)) if valid else ([], [])
        return cells, self.drag.data.color, valid, rows, cols

    def hints(self) -> set:
        """Когда мест осталось мало, подсвечиваем их."""
        if not self.drag:
            return set()
        spots = self.session.board.valid_positions(self.drag.data.cells)
        if len(spots) > 6:
            return set()
        return {(row + r, col + c) for row, col in spots for r, c in self.drag.data.cells}

    def draw_header(self, target) -> None:
        render.text(target, "BLOCK BLAST", 34, C.WHITE, (300, 36))
        for rect, title in ((pygame.Rect(18, 78, 150, 88), "РЕКОРД"), (pygame.Rect(432, 78, 150, 88), "COMBO")):
            render.panel(target, rect)
            render.text(target, title, 15, C.MUTED, (rect.centerx, rect.y + 22))
        render.text(target, str(self.app.storage["best_score"]), 30, C.GOLD, (93, 134))
        combo = self.session.combo
        color = ComboBanner.color_for(combo) if combo else C.MUTED
        render.text(target, f"x{combo}" if combo else "—", 34, color, (507, 134))
        render.text(target, "СЧЁТ", 15, C.MUTED, (300, 87))
        render.text(target, str(int(self.shown_score)), 58, C.WHITE, (300, 135),
                    scale=1 + 0.14 * self.score_bump)

    def draw(self, target) -> None:
        self.draw_header(target)
        self.view.draw(target, self.session.board, self.preview(), self.hints())
        for i, piece in enumerate(self.pieces):
            slot = pygame.Rect(0, 0, 172, 156)
            slot.center = (C.SLOT_CENTERS[i], C.TRAY_Y)
            target.blit(render.rounded(slot.size, (255, 255, 255, 12), 18), slot)
            if piece and piece is not self.drag:
                piece.draw(target, usable=piece.flight is not None or self.session.fits(i))
        render.text(target, "Перетащи фигуру на поле  •  R — заново  •  Esc — меню", 15, C.MUTED, (300, 888))
        super().draw(target)
        self.particles.draw(target)
        self.banner.draw(target, BOARD_CENTER)
        for t in self.texts:
            t.draw(target)
        if self.drag:
            self.drag.draw(target)
        if self.over_time is not None:
            self.draw_game_over(target)

    def draw_game_over(self, target) -> None:
        dim = pygame.Surface((C.WIDTH, C.HEIGHT), pygame.SRCALPHA)
        dim.fill((5, 6, 16, int(200 * ease_out_cubic(self.over_time / 0.5))))
        target.blit(dim, (0, 0))
        slide = round((1 - ease_out_back((self.over_time - 0.1) / 0.55)) * 700)
        render.panel(target, pygame.Rect(70, 210 + slide, 460, 500), radius=28)
        render.text(target, "GAME OVER", 58, C.WHITE, (300, 275 + slide))
        render.text(target, "ИТОГОВЫЙ СЧЁТ", 17, C.MUTED, (300, 340 + slide))
        counted = int(self.session.score * ease_out_cubic((self.over_time - 0.4) / 1.0))
        render.text(target, str(counted), 68, C.WHITE, (300, 392 + slide))
        render.text(target, "НОВЫЙ РЕКОРД!" if self.record else f"Лучший: {self.app.storage['best_score']}",
                    28, C.GOLD, (300, 462 + slide),
                    scale=1 + (0.06 * math.sin(self.over_time * 6) if self.record else 0))
        for b in self.over_buttons:
            b.offset_y = slide
            b.draw(target)
