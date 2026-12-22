import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QGuiApplication

from ui.translation_bubble import TranslationBubble
from ui.floating_icon import FloatingIcon
from core.selection_listener import SelectionListener
from core.clipboard import get_selected_text
from core.translator import translate

app = QApplication(sys.argv)

# Lấy tỷ lệ DPI của màn hình chính (ví dụ 1.25 nếu scale 125%)
screen = QGuiApplication.primaryScreen()
dpr = screen.devicePixelRatio()

bubble = TranslationBubble()
icon = FloatingIcon()

selected_text_holder = {"text": ""}


def on_selection_started():
    icon.hide()


def on_selection_made(x: int, y: int):
    QTimer.singleShot(50, lambda: _handle_selection(x, y))


def _handle_selection(x: int, y: int):
    text = get_selected_text()
    if not text or len(text) < 2:
        icon.hide()
        return

    selected_text_holder["text"] = text

    # Bù DPI nếu màn hình scale > 100%
    # pynput trả pixel vật lý, Qt cần pixel logic (hoặc ngược lại tùy OS)
    qx = int(x / dpr) if dpr != 1.0 else x
    qy = int(y / dpr) if dpr != 1.0 else y

    # Đặt icon ngay dưới con trỏ chuột 10px và lệch phải 4px
    icon.show_at(qx + 4, qy + 10)


def on_icon_clicked():
    text = selected_text_holder["text"]
    if not text:
        return

    translated = translate(text)
    bubble.set_data(
        word=text,
        translation=translated,
        phonetic=""
    )
    bubble.show()
    bubble.raise_()


listener = SelectionListener()
listener.selection_started.connect(on_selection_started)
listener.selection_made.connect(on_selection_made)
listener.start()

icon.clicked.connect(on_icon_clicked)

sys.exit(app.exec())