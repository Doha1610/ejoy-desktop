import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QGuiApplication

from ui.translation_bubble import TranslationBubble
from ui.floating_icon import FloatingIcon
from core.selection_listener import SelectionListener
from core.clipboard import get_selected_text
from core.translator import translate

print("[BOOT] Bắt đầu khởi tạo app...", flush=True)
app = QApplication(sys.argv)

screen = QGuiApplication.primaryScreen()
dpr = screen.devicePixelRatio()

bubble = TranslationBubble()
icon = FloatingIcon()

selected_text_holder = {"text": ""}
is_handling = {"flag": False}


def is_click_on_icon(cx: int, cy: int) -> bool:
    """Kiểm tra tọa độ chuột (pixel vật lý) có nằm trong vùng icon (pixel logic Qt) không"""
    if not icon.isVisible():
        return False
    # Đổi tọa độ Qt của icon sang pixel vật lý để so với pynput
    ix = int(icon.x() * dpr)
    iy = int(icon.y() * dpr)
    iw = int(icon.width() * dpr)
    ih = int(icon.height() * dpr)
    return ix <= cx <= ix + iw and iy <= cy <= iy + ih


def on_selection_started(x: int, y: int):
    if is_click_on_icon(x, y):
        # Click vào icon -> không ẩn icon, để Qt xử lý
        return
    if is_handling["flag"]:
        return
    icon.hide()


def on_selection_made(x: int, y: int):
    if is_handling["flag"]:
        is_handling["flag"] = False
        return
    QTimer.singleShot(50, lambda: _handle_selection(x, y))


def _handle_selection(x: int, y: int):
    text = get_selected_text()
    if not text or len(text) < 2:
        icon.hide()
        return

    selected_text_holder["text"] = text
    qx = int(x / dpr) if dpr != 1.0 else x
    qy = int(y / dpr) if dpr != 1.0 else y
    icon.show_at(qx + 4, qy + 10)


def on_icon_clicked():
    print("[EVENT] >>> on_icon_clicked <<<", flush=True)
    is_handling["flag"] = True
    icon.hide()

    text = selected_text_holder["text"]
    if not text:
        return

    bubble.show_at(400, 300)

    def do_translate():
        translated = translate(text)
        bubble.set_data(word=text, translation=translated, phonetic="")

    QTimer.singleShot(30, do_translate)


listener = SelectionListener()
listener.selection_started.connect(on_selection_started)
listener.selection_made.connect(on_selection_made)
listener.start()

icon.clicked.connect(on_icon_clicked)

sys.exit(app.exec())