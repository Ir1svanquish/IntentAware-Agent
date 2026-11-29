"""Small status window that stays above the workspace without taking focus."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class FocusIndicator(QWidget):
    opened = Signal()

    def __init__(self) -> None:
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("IntentAware Focus Indicator")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(190, 54)
        self.setStyleSheet("""
            QFrame#focusPill {
                background: #152338;
                border: 1px solid #314663;
                border-radius: 16px;
            }
            QLabel { color: #f3f7ff; font-size: 12px; font-weight: 600; }
            QLabel#focusBrand { color: #a6b8cf; font-size: 10px; }
            QPushButton { color: #c4d5eb; border: 0; font-size: 19px; font-weight: 600; }
            QPushButton:hover { background: #273a54; border-radius: 8px; }
        """)
        card = QFrame()
        card.setObjectName("focusPill")
        row = QHBoxLayout(card)
        row.setContentsMargins(12, 5, 6, 5)
        row.setSpacing(9)
        self.dot = QLabel()
        self.dot.setFixedSize(10, 10)
        row.addWidget(self.dot)
        text = QVBoxLayout()
        text.setSpacing(0)
        brand = QLabel("IntentAware")
        brand.setObjectName("focusBrand")
        text.addWidget(brand)
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        text.addWidget(self.status)
        row.addLayout(text, 1)
        self.button = QPushButton("›")
        self.button.setFixedSize(30, 34)
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self.opened.emit)
        row.addWidget(self.button)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(card)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.opened.emit()
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def present(self, message: str, color: str) -> None:
        self.dot.setStyleSheet(f"background: {color}; border-radius: 5px;")
        self.status.setText(message)
        self.button.setAccessibleName(message)
        self.setToolTip(message)

    def dock_on(self, screen) -> None:
        if screen is not None:
            area = screen.availableGeometry()
            self.move(max(area.left(), area.right() + 1 - self.width() - 16),
                      max(area.top(), area.bottom() + 1 - self.height() - 16))
