from PySide6.QtGui import QPainter, QPen, QColor
import time

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QMessageBox
)

from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import (
    QFont, QPainter, QPen
)

from config import APP_NAME


STYLESHEET = """
QWidget {
    background-color: #101114;
    color: #eeeeee;
    font-family: Segoe UI;
    font-size: 13px;
}

QFrame#card {
    background-color: #1b1d22;
    border: 1px solid #292c33;
    border-radius: 14px;
}

QLabel#title {
    font-size: 23px;
    font-weight: bold;
}

QLabel#subtitle {
    color: #9297a1;
}

QLabel#percentage {
    font-size: 19px;
    font-weight: bold;
}

QLabel#stat {
    font-size: 15px;
}

QPushButton {
    background-color: #292c33;
    border: none;
    border-radius: 9px;
    padding: 11px 16px;
}

QPushButton:hover {
    background-color: #393d46;
}

QPushButton#reset {
    background-color: #8d3434;
}

QPushButton#reset:hover {
    background-color: #a74343;
}
"""


class DeviceIcon(QWidget):

    def __init__(self, icon_type, parent=None):
        super().__init__(parent)

        self.icon_type = icon_type
        self.color = "#ffffff"

        self.setFixedSize(34, 34)

    def set_color(self, color):
        self.color = color
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(self.color))
        pen.setWidth(2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        if self.icon_type == "mouse":

            painter.drawRoundedRect(
                QRectF(9, 3, 16, 28),
                8, 8
            )

            painter.drawLine(17, 4, 17, 13)
            painter.drawLine(17, 8, 17, 12)

        elif self.icon_type == "keyboard":

            painter.drawRoundedRect(
                QRectF(2, 8, 30, 19),
                4, 4
            )

            for row in range(2):
                for col in range(5):

                    x = 6 + col * 5
                    y = 12 + row * 6

                    painter.drawRoundedRect(
                        QRectF(x, y, 3, 3),
                        0.7, 0.7
                    )

            painter.drawLine(11, 23, 23, 23)

        elif self.icon_type == "headphones":

            painter.drawArc(
                QRectF(5, 3, 24, 26),
                0, 180 * 16
            )

            painter.drawRoundedRect(
                QRectF(4, 16, 6, 12),
                2, 2
            )

            painter.drawRoundedRect(
                QRectF(24, 16, 6, 12),
                2, 2
            )

        painter.end()


class DeviceItem(QFrame):

    def __init__(self, icon_type):

        super().__init__()

        self.setObjectName("card")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 12, 18, 12)
        layout.setSpacing(14)

        self.icon = DeviceIcon(icon_type)

        self.percentage = QLabel("—")
        self.percentage.setObjectName("percentage")

        layout.addWidget(self.icon)
        layout.addStretch()
        layout.addWidget(self.percentage)

    def update_value(self, battery, wired=False):

        if battery is None:

            self.percentage.setText("—")
            self.icon.set_color("#777d87")
            self.percentage.setStyleSheet(
                "color: #777d87;"
            )
            return

        battery = max(0, min(100, int(battery)))

        self.percentage.setText(f"{battery}%")

        if wired:
            color = "#36c77a"
        elif battery < 10:
            color = "#ed5555"
        else:
            color = "#ffffff"

        self.icon.set_color(color)

        self.percentage.setStyleSheet(
            f"color: {color};"
        )


class MainWindow(QWidget):

    def __init__(self, database, tracker, monitor):

        super().__init__()

        self.db = database
        self.tracker = tracker
        self.monitor = monitor

        self.start_time = time.monotonic()

        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(400, 470)
        self.resize(460, 520)

        self.setStyleSheet(STYLESHEET)

        self.setup_ui()

        self.monitor.devices_updated.connect(
            self.update_devices
        )

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(
            self.refresh_statistics
        )
        self.refresh_timer.start(1000)

    def setup_ui(self):

        main = QVBoxLayout(self)
        main.setContentsMargins(22, 20, 22, 20)
        main.setSpacing(14)

        title = QLabel("Device Monitor")
        title.setObjectName("title")

        subtitle = QLabel("Мониторинг устройств")
        subtitle.setObjectName("subtitle")

        main.addWidget(title)
        main.addWidget(subtitle)

        devices_title = QLabel("Устройства")
        devices_title.setFont(
            QFont("Segoe UI", 14, QFont.Weight.Bold)
        )

        main.addWidget(devices_title)

        self.mouse_item = DeviceItem("mouse")
        self.keyboard_item = DeviceItem("keyboard")
        self.headphones_item = DeviceItem("headphones")

        main.addWidget(self.mouse_item)
        main.addWidget(self.keyboard_item)
        main.addWidget(self.headphones_item)

        stats_card = QFrame()
        stats_card.setObjectName("card")

        stats_layout = QVBoxLayout(stats_card)
        stats_layout.setContentsMargins(18, 16, 18, 16)
        stats_layout.setSpacing(10)

        stats_title = QLabel("Активность")
        stats_title.setFont(
            QFont("Segoe UI", 14, QFont.Weight.Bold)
        )

        self.mouse_label = QLabel()
        self.mouse_label.setObjectName("stat")

        self.click_details = QLabel()
        self.click_details.setObjectName("subtitle")

        self.keyboard_label = QLabel()
        self.keyboard_label.setObjectName("stat")

        self.total_label = QLabel()
        self.total_label.setObjectName("stat")

        self.runtime_label = QLabel()
        self.runtime_label.setObjectName("subtitle")

        stats_layout.addWidget(stats_title)
        stats_layout.addWidget(self.mouse_label)
        stats_layout.addWidget(self.click_details)
        stats_layout.addWidget(self.keyboard_label)
        stats_layout.addWidget(self.total_label)
        stats_layout.addWidget(self.runtime_label)

        main.addWidget(stats_card)

        reset_button = QPushButton("Сбросить статистику")
        reset_button.setObjectName("reset")
        reset_button.clicked.connect(
            self.reset_statistics
        )

        main.addWidget(reset_button)

        main.addStretch()

        self.refresh_statistics()

    def update_devices(self, devices):

        mouse_found = False
        keyboard_found = False
        headphones_battery = None
        headphones_found = False

        for device in devices:

            icon = device.get("icon")
            battery = device.get("battery")
            wired = device.get("wired", False)

            if icon == "mouse":

                mouse_found = True

                self.mouse_item.update_value(
                    battery,
                    wired
                )

            elif icon == "keyboard":

                keyboard_found = True

                self.keyboard_item.update_value(
                    battery,
                    wired
                )

            elif icon == "headphones" and not headphones_found:

                headphones_found = True
                headphones_battery = battery

        if not mouse_found:
            self.mouse_item.update_value(None)

        if not keyboard_found:
            self.keyboard_item.update_value(None)

        self.headphones_item.update_value(
            headphones_battery,
            False
        )

    def refresh_statistics(self):

        stats = self.db.get_statistics()

        total_clicks = stats["total_clicks"]

        self.mouse_label.setText(
            f"Клики: {total_clicks}"
        )

        self.click_details.setText(
            f"ЛКМ: {stats['left']}   "
            f"ПКМ: {stats['right']}   "
            f"СКМ: {stats['middle']}"
        )

        self.keyboard_label.setText(
            f"Нажатия клавиатуры: {stats['keyboard']}"
        )

        self.total_label.setText(
            f"Всего событий: "
            f"{total_clicks + stats['keyboard']}"
        )

        elapsed = int(
            time.monotonic() - self.start_time
        )

        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60

        self.runtime_label.setText(
            f"Работа приложения: "
            f"{hours:02}:{minutes:02}:{seconds:02}"
        )

    def reset_statistics(self):

        answer = QMessageBox.question(
            self,
            "Сброс статистики",
            "Вы действительно хотите обнулить счётчики?"
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.db.reset_statistics()

            self.monitor.current_mouse_clicks = 0
            self.monitor.current_keyboard_presses = 0

            self.refresh_statistics()

    def closeEvent(self, event):

        event.ignore()
        self.hide()
