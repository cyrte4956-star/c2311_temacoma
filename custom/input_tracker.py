from pynput import mouse, keyboard
from PySide6.QtCore import QObject, Signal


class InputTracker(QObject):

    statistics_updated = Signal(str)

    def __init__(self):
        super().__init__()

        self.mouse_listener = None
        self.keyboard_listener = None

        self.running = False

    def start(self):

        if self.running:
            return

        self.running = True

        self.mouse_listener = mouse.Listener(
            on_click=self.on_mouse_click
        )

        self.keyboard_listener = keyboard.Listener(
            on_press=self.on_key_press
        )

        self.mouse_listener.start()
        self.keyboard_listener.start()

    def on_mouse_click(self, x, y, button, pressed):

        if not pressed:
            return

        event = None

        if button == mouse.Button.left:
            event = "left"

        elif button == mouse.Button.right:
            event = "right"

        elif button == mouse.Button.middle:
            event = "middle"

        if event:
            self.statistics_updated.emit(event)

    def on_key_press(self, key):

        # Не читаем и не сохраняем значение key.
        self.statistics_updated.emit("keyboard")

    def stop(self):

        self.running = False

        if self.mouse_listener:
            self.mouse_listener.stop()

        if self.keyboard_listener:
            self.keyboard_listener.stop()