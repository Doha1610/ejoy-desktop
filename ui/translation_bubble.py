import json
import os
from PyQt6.QtCore import Qt, QUrl, QObject, pyqtSlot
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtGui import QGuiApplication


class Bridge(QObject):
    def __init__(self):
        super().__init__()
        self.window = None

    @pyqtSlot()
    def closeBubble(self):
        if self.window:
            self.window.hide_bubble()

    @pyqtSlot()
    def startDrag(self):
        if self.window:
            self.window.raise_()

    @pyqtSlot(int, int)
    def dragMove(self, dx, dy):
        if self.window:
            pos = self.window.pos()
            self.window.move(pos.x() + dx, pos.y() + dy)


class TranslationBubble(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._is_loaded = False
        self._pending_data = None
        self._visible_on_screen = False

        self.view = QWebEngineView(self)
        self.view.page().setBackgroundColor(Qt.GlobalColor.transparent)

        self.channel = QWebChannel(self.view.page())
        self.bridge = Bridge()
        self.bridge.window = self
        self.channel.registerObject("bridge", self.bridge)
        self.view.page().setWebChannel(self.channel)

        html_path = os.path.abspath("web/bubble.html")
        self.view.load(QUrl.fromLocalFile(html_path))
        self.view.loadFinished.connect(self._on_load_finished)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.view)
        self.resize(380, 420)

        # Khởi tạo WebEngine ngầm nhưng đẩy ra ngoài màn hình
        self.move(-5000, -5000)
        self.show()

    def _on_load_finished(self, ok: bool):
        print(f"[BUBBLE] loadFinished ok={ok}", flush=True)
        self._is_loaded = ok
        if ok and self._pending_data is not None:
            data = self._pending_data
            self._pending_data = None
            self._apply_data(data)

    def _apply_data(self, data: dict):
        js = f"window.updateBubbleData({json.dumps(data, ensure_ascii=False)});"
        self.view.page().runJavaScript(js)

    def set_data(self, word: str, translation: str, phonetic: str = ""):
        data = {
            "word": word,
            "translation": translation,
            "phonetic": phonetic,
        }
        if self._is_loaded:
            self._apply_data(data)
        else:
            self._pending_data = data

    def hide_bubble(self):
        self._visible_on_screen = False
        self.move(-5000, -5000)

    def show_at(self, x: int, y: int):
        """Hiện bong bóng gần tọa độ x, y và tự né mép màn hình"""
        screen = QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        w, h = self.width(), self.height()

        # Né mép phải và mép dưới
        if x + w > geo.right():
            x = geo.right() - w - 8
        if y + h > geo.bottom():
            y = geo.bottom() - h - 8
        if x < geo.left():
            x = geo.left() + 8
        if y < geo.top():
            y = geo.top() + 8

        print(f"[BUBBLE] show_at {x}, {y}", flush=True)
        self._visible_on_screen = True
        self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()

    def is_shown_on_screen(self) -> bool:
        return self._visible_on_screen