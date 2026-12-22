import json
import os
from PyQt6.QtCore import Qt, QUrl, QObject, pyqtSlot
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWidgets import QWidget, QVBoxLayout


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

        # Ẩn cửa sổ đúng cách, không đẩy ra -10000
        self.hide()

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
        self.hide()

    def show_at(self, x: int, y: int):
        print(f"[BUBBLE] show_at {x}, {y}", flush=True)
        self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()