import os
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout


class ClickableLabel(QLabel):
    clicked = pyqtSignal()

    def mousePressEvent(self, event):
        print("[ICON] ClickableLabel mousePressEvent", flush=True)
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
        else:
            super().mousePressEvent(event)


class FloatingIcon(QWidget):
    clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(28, 28)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        icon_path = os.path.abspath("assets/icon.png")
        pixmap = QPixmap(icon_path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                24, 24,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            print(f"[ICON] Đã load ảnh: {icon_path}", flush=True)
        else:
            print(f"[ICON] LỖI: Không tìm thấy ảnh: {icon_path}", flush=True)

        self.label = ClickableLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setPixmap(pixmap)
        self.label.setStyleSheet("""
            QLabel {
                background-color: rgba(30, 144, 255, 0.35);
                border: 1px solid red;
                border-radius: 14px;
            }
        """)
        layout.addWidget(self.label)
        self.label.clicked.connect(self._on_label_clicked)

    def _on_label_clicked(self):
        print("[ICON] _on_label_clicked -> emit clicked", flush=True)
        self.clicked.emit()
        QTimer.singleShot(80, self.hide)

    def show_at(self, x: int, y: int):
        print(f"[ICON] show_at {x}, {y}", flush=True)
        self.move(x, y)
        self.show()
        self.raise_()