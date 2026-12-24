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
icon_pos_holder = {"x": 0, "y": 0}


def is_click_on_icon(cx: int, cy: int) -> bool:
    if not icon.isVisible():
        return False
    ix = int(icon.x() * dpr)
    iy = int(icon.y() * dpr)
    iw = int(icon.width() * dpr)
    ih = int(icon.height() * dpr)
    return ix <= cx <= ix + iw and iy <= cy <= iy + ih


def on_selection_started(x: int, y: int):
    if is_click_on_icon(x, y):
        return
    if is_handling["flag"]:
        return

    if bubble.is_shown_on_screen():
        bx = int(bubble.x() * dpr)
        by = int(bubble.y() * dpr)
        bw = int(bubble.width() * dpr)
        bh = int(bubble.height() * dpr)
        if not (bx <= x <= bx + bw and by <= y <= by + bh):
            bubble.hide_bubble()

    icon.hide()


def on_selection_made(x: int, y: int):
    if is_handling["flag"]:
        is_handling["flag"] = False
        return
    QTimer.singleShot(50, lambda: _handle_selection(x, y))


def on_click_single(x: int, y: int):
    # Click đơn ra ngoài -> ẩn icon
    if not is_click_on_icon(x, y):
        icon.hide()


def _handle_selection(x: int, y: int):
    text = get_selected_text()
    if not text or len(text) < 2:
        icon.hide()
        return

    selected_text_holder["text"] = text
    qx = int(x / dpr) if dpr != 1.0 else x
    qy = int(y / dpr) if dpr != 1.0 else y
    icon_pos_holder["x"] = qx
    icon_pos_holder["y"] = qy
    icon.show_at(qx + 4, qy + 10)


def on_icon_clicked():
    is_handling["flag"] = True
    icon.hide()

    text = selected_text_holder["text"]
    if not text:
        return

    bx = icon_pos_holder["x"] + 16
    by = icon_pos_holder["y"] + 16
    bubble.show_at(bx, by)

    def do_translate():
        translated = translate(text)
        bubble.set_data(word=text, translation=translated, phonetic="")

    QTimer.singleShot(30, do_translate)


listener = SelectionListener()
listener.selection_started.connect(on_selection_started)
listener.selection_made.connect(on_selection_made)
listener.click_single.connect(on_click_single)
listener.start()

icon.clicked.connect(on_icon_clicked)

sys.exit(app.exec())