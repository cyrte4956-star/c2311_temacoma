import math
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtMultimedia import QMediaDevices
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QMainWindow,
                               QPushButton, QSizePolicy, QSlider, QVBoxLayout, QWidget)

import background
from face import NEUTRAL, AsciiFace
from tracker import Tracker

STYLE = """
QWidget { background:#000; color:#d6d6d6; font-family:'Segoe UI'; font-size:13px; }
QLabel#panel { border:1px solid #2a2a2e; border-radius:10px; }
QPushButton, QComboBox { background:#202024; border:1px solid #34343a;
  border-radius:6px; padding:7px 14px; }
QPushButton:hover, QPushButton:focus { border-color:#8a8a94; }
QSlider::groove:horizontal { height:4px; background:#2a2a2e; }
QSlider::handle:horizontal { width:14px; margin:-6px 0; border-radius:7px; background:#d6d6d6; }
"""


def screen():
    label = QLabel()
    label.setObjectName("panel")
    label.setAlignment(Qt.AlignCenter)
    label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
    return label


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ASCII-лицо")
        self.resize(1280, 800)
        self.tracker = None
        self.face = AsciiFace()
        self.photo = None
        image = background.load(1600, 1200)
        if image is not None:
            self.photo = QPixmap.fromImage(QImage(image.data, 1600, 1200, 4800,
                                                  QImage.Format_RGB888).copy())
        self.pose = dict(NEUTRAL)
        self.zero = {}
        self.raw = None
        self.last = time.perf_counter()

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        top, views, bottom = QHBoxLayout(), QHBoxLayout(), QHBoxLayout()
        self.cameras = QComboBox()
        self.cameras.setMinimumWidth(240)
        top.addWidget(self.cameras)
        self.button = self.add_button(top, "Запустить камеру", self.toggle)
        self.add_button(top, "Обновить список", self.refresh)
        self.add_button(top, "Калибровать", self.calibrate)
        self.add_button(top, "Полный экран (F11)", self.fullscreen)
        top.addStretch()
        self.info = QLabel("Камера выключена")
        self.indicator = QLabel()
        self.fps = QLabel("FPS: 0")
        for widget in (self.info, self.indicator, self.fps):
            top.addWidget(widget)

        self.video, self.canvas = screen(), screen()
        views.addWidget(self.video, 4)
        views.addWidget(self.canvas, 6)

        self.sense = self.add_slider(bottom, "Чувствительность глаз", 50, 300, 160)
        self.smooth = self.add_slider(bottom, "Плавность", 0, 100, 35)
        self.size_ = self.add_slider(bottom, "Размер лица", 50, 140, 100)
        layout.addLayout(top)
        layout.addLayout(views, 1)
        layout.addLayout(bottom)

        QShortcut(QKeySequence("F11"), self, self.fullscreen)
        QShortcut(QKeySequence("Esc"), self, self.showMaximized)
        self.refresh()
        self.set_detected(False)
        self.timer = QTimer(self, interval=33)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def add_button(self, layout, text, action):
        button = QPushButton(text)
        button.clicked.connect(action)
        layout.addWidget(button)
        return button

    def add_slider(self, layout, text, low, high, value):
        slider = QSlider(Qt.Horizontal)
        slider.setRange(low, high)
        slider.setValue(value)
        layout.addWidget(QLabel(text))
        layout.addWidget(slider, 1)
        return slider

    def refresh(self):
        self.cameras.clear()
        names = [d.description() for d in QMediaDevices.videoInputs()]
        self.cameras.addItems(names)
        if not names:
            self.info.setText("Камеры не найдены")

    def toggle(self):
        if self.tracker:
            self.button.setEnabled(False)
            self.tracker.requestInterruption()
            return
        if self.cameras.currentIndex() < 0:
            self.info.setText("Подключите камеру и обновите список")
            return
        self.tracker = Tracker(self.cameras.currentIndex())
        self.tracker.status.connect(self.info.setText)
        self.tracker.failed.connect(self.info.setText)
        self.tracker.finished.connect(self.stopped)
        self.tracker.start()
        self.button.setText("Остановить камеру")
        self.cameras.setEnabled(False)

    def stopped(self):
        self.tracker = self.raw = None
        self.video.clear()
        self.set_detected(False)
        self.fps.setText("FPS: 0")
        self.button.setText("Запустить камеру")
        self.button.setEnabled(True)
        self.cameras.setEnabled(True)
        if self.info.text() == "Камера работает":
            self.info.setText("Камера выключена")

    def set_detected(self, found):
        self.indicator.setText("● Лицо найдено" if found else "● Лица нет")
        self.indicator.setStyleSheet("color:#5fd38a" if found else "color:#d36a5f")

    def calibrate(self):
        """Текущий взгляд и положение головы считать нейтральными."""
        if self.raw:
            self.zero = {k: self.raw[k] for k in ("gx", "gy", "yaw", "pitch", "roll")}
            self.info.setText("Калибровка выполнена")

    def fullscreen(self):
        self.showMaximized() if self.isFullScreen() else self.showFullScreen()

    def tick(self):
        now = time.perf_counter()
        dt, self.last = now - self.last, now
        data = self.tracker.latest if self.tracker else None
        target = NEUTRAL
        if data:
            frame, self.raw, fps = data
            h, w = frame.shape[:2]
            image = QImage(frame.data, w, h, w * 3, QImage.Format_RGB888)
            self.video.setPixmap(QPixmap.fromImage(image).scaled(
                self.video.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.fps.setText(f"FPS: {fps:.0f}")
            self.set_detected(self.raw is not None)
            if self.raw:
                target = {k: v - self.zero.get(k, 0) for k, v in self.raw.items()}
                gain = self.sense.value() / 100
                for k in ("gx", "gy"):
                    target[k] = max(-1, min(1, target[k] * gain))
        tau = self.smooth.value() / 400
        for key, value in target.items():
            t = tau * (.2 if key.startswith("blink") else .4 if key[0] == "g" else 1)
            alpha = 1 - math.exp(-dt / t) if t > 0 else 1
            self.pose[key] += (value - self.pose[key]) * alpha
        size = self.canvas.size()
        w, h = size.width() - 4, size.height() - 4
        if w < 50 or h < 50:
            return
        result = QPixmap(w, h)
        result.fill(QColor("black"))
        painter = QPainter(result)
        if self.photo:
            photo = self.photo.scaled(w, h, Qt.KeepAspectRatioByExpanding,
                                      Qt.SmoothTransformation)
            painter.drawPixmap((w - photo.width()) // 2, (h - photo.height()) // 2, photo)
        image = self.face.render(w, h, self.pose, self.size_.value() / 100)
        painter.drawImage((w - image.width()) // 2, (h - image.height()) // 2, image)
        painter.end()
        self.canvas.setPixmap(result)

    def closeEvent(self, event):
        self.timer.stop()
        if self.tracker:
            self.tracker.requestInterruption()
            self.tracker.wait(5000)
        event.accept()