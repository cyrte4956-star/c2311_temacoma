import os
import sys
import winreg

from PySide6.QtWidgets import (
    QSystemTrayIcon, QMenu, QApplication
)

from PySide6.QtGui import QIcon, QAction


class SystemTray(QSystemTrayIcon):

    def __init__(self, window, database):

        super().__init__(window)

        self.window = window
        self.db = database

        self.setToolTip("Device Monitor")

        self.setIcon(
            QApplication.style().standardIcon(
                QApplication.style().StandardPixmap.SP_ComputerIcon
            )
        )

        menu = QMenu()

        open_action = QAction("Открыть Device Monitor", self)
        open_action.triggered.connect(self.show_window)

        self.autostart_action = QAction(
            "Запускать вместе с Windows",
            self
        )

        self.autostart_action.setCheckable(True)
        self.autostart_action.setChecked(self.is_autostart_enabled())

        self.autostart_action.toggled.connect(
            self.set_autostart
        )

        self.minimized_action = QAction(
            "Запускать свёрнутым",
            self
        )

        self.minimized_action.setCheckable(True)
        self.minimized_action.setChecked(
            self.db.get_setting("start_minimized", False)
        )

        self.minimized_action.toggled.connect(
            lambda value: self.db.set_setting(
                "start_minimized", value
            )
        )

        quit_action = QAction("Выход", self)
        quit_action.triggered.connect(
            QApplication.instance().quit
        )

        menu.addAction(open_action)
        menu.addSeparator()
        menu.addAction(self.autostart_action)
        menu.addAction(self.minimized_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self.setContextMenu(menu)

        self.activated.connect(self.on_activated)

        self.show()

    def show_window(self):

        self.window.show()
        self.window.showNormal()
        self.window.activateWindow()

    def on_activated(self, reason):

        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window()

    def is_autostart_enabled(self):

        try:

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ
            )

            try:
                winreg.QueryValueEx(key, "DeviceMonitor")
                return True

            except FileNotFoundError:
                return False

            finally:
                winreg.CloseKey(key)

        except OSError:
            return False

    def set_autostart(self, enabled):

        try:

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )

            if enabled:

                python_exe = sys.executable

                if python_exe.lower().endswith("python.exe"):

                    pythonw = python_exe[:-10] + "pythonw.exe"

                    if os.path.exists(pythonw):
                        python_exe = pythonw

                script = os.path.abspath(
                    sys.argv[0]
                )

                minimized = self.db.get_setting(
                    "start_minimized", False
                )

                command = f'"{python_exe}" "{script}"'

                if minimized:
                    command += " --minimized"

                winreg.SetValueEx(
                    key,
                    "DeviceMonitor",
                    0,
                    winreg.REG_SZ,
                    command
                )

            else:

                try:
                    winreg.DeleteValue(key, "DeviceMonitor")
                except FileNotFoundError:
                    pass

            winreg.CloseKey(key)

            self.showMessage(
                "Device Monitor",
                "Настройки автозапуска обновлены",
                QSystemTrayIcon.MessageIcon.Information,
                2500
            )

        except OSError as error:

            self.showMessage(
                "Ошибка автозапуска",
                str(error),
                QSystemTrayIcon.MessageIcon.Warning,
                4000
            )