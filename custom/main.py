import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Slot

from config import APP_NAME, APP_VERSION

from database import Database
from input_tracker import InputTracker
from device_monitor import DeviceMonitor
from main_window import MainWindow
from tray import SystemTray


class InputHandler(QObject):

    def __init__(self, database, monitor):

        super().__init__()

        self.db = database
        self.monitor = monitor

    @Slot(str)
    def handle_event(self, event):

        self.db.add_event(event)
        self.monitor.register_event(event)


def main():

    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    app.setQuitOnLastWindowClosed(False)

    database = Database()

    tracker = InputTracker()

    monitor = DeviceMonitor(database)

    window = MainWindow(
        database,
        tracker,
        monitor
    )

    handler = InputHandler(
        database,
        monitor
    )

    tracker.statistics_updated.connect(
        handler.handle_event
    )

    tray = SystemTray(
        window,
        database
    )

    app.device_tray = tray

    monitor.start()
    tracker.start()

    start_minimized = (
        "--minimized" in sys.argv
        or database.get_setting("start_minimized", False)
    )

    if not start_minimized:
        window.show()

    def cleanup():

        monitor.stop()
        tracker.stop()
        database.close()

    app.aboutToQuit.connect(cleanup)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()