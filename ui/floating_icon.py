from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout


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

        self.setFixedSize(32, 32)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.label = QLabel("A", self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("""
            QLabel {
                background-color: #1e90ff;
                color: white;
                font-weight: bold;
                font-size: 16px;
                border-radius: 16px;
                border: 2px solid white;
            }
            QLabel:hover {
                background-color: #0066cc;
            }
        """)
        layout.addWidget(self.label)

    def show_at(self, x: int, y: int):
        """Hiển thị icon tại tọa độ (x, y) trên màn hình."""
        self.move(x, y)
        self.show()
        self.raise_()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            self.hide()