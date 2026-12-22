import sys
from PyQt6.QtWidgets import QApplication
from ui.translation_bubble import TranslationBubble

app = QApplication(sys.argv)
bubble = TranslationBubble()

# Đợi HTML load xong mới bơm dữ liệu test
def on_load_finished(ok):
    if ok:
        bubble.set_data(
            word="hello",
            translation="xin chào",
            phonetic="US [həˈloʊ] · UK [həˈləʊ]"
        )

bubble.view.loadFinished.connect(on_load_finished)
bubble.show()

sys.exit(app.exec())