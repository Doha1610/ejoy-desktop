from pynput import mouse
from PyQt6.QtCore import QObject, pyqtSignal


class SelectionListener(QObject):
    selection_started = pyqtSignal(int, int)
    selection_made = pyqtSignal(int, int)
    click_single = pyqtSignal(int, int)

    def __init__(self):
        super().__init__()
        self._start_x = None
        self._start_y = None
        self._listener = None

    def start(self):
        self._listener = mouse.Listener(on_click=self._on_click)
        self._listener.start()

    def stop(self):
        if self._listener:
            self._listener.stop()

    def _on_click(self, x, y, button, pressed):
        if button != mouse.Button.left:
            return

        if pressed:
            self._start_x = x
            self._start_y = y
            self.selection_started.emit(x, y)
        else:
            if self._start_x is None or self._start_y is None:
                return

            dx = abs(x - self._start_x)
            dy = abs(y - self._start_y)

            if dx > 5 or dy > 5:
                self.selection_made.emit(x, y)
            else:
                self.click_single.emit(x, y)

            self._start_x = None
            self._start_y = None