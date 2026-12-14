"""A draggable focus signal that stays above the workspace without taking focus."""

from math import cos, tau

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt, Signal, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

from intentaware.localization import tr

from .icons import icon


class SignalLamp(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(60, 60)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.color = QColor("#84908b")
        self.breath = 0.0
        self.pulse = 0.0
        self.corners = QPainterPath()
        self.corners.moveTo(17, 5)
        self.corners.lineTo(9, 5)
        self.corners.quadTo(5, 5, 5, 9)
        self.corners.lineTo(5, 17)
        self.corners.moveTo(43, 5)
        self.corners.lineTo(51, 5)
        self.corners.quadTo(55, 5, 55, 9)
        self.corners.lineTo(55, 17)
        self.corners.moveTo(55, 43)
        self.corners.lineTo(55, 51)
        self.corners.quadTo(55, 55, 51, 55)
        self.corners.lineTo(43, 55)
        self.corners.moveTo(17, 55)
        self.corners.lineTo(9, 55)
        self.corners.quadTo(5, 55, 5, 51)
        self.corners.lineTo(5, 43)

    def paintEvent(self, _event) -> None:
        intensity = 0.56 + 0.44 * self.breath + 0.75 * self.pulse
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QPen(QColor("#394941"), 1))
            painter.setBrush(QColor("#18221e"))
            painter.drawEllipse(QRectF(7.5, 7.5, 45, 45))

            painter.setPen(Qt.PenStyle.NoPen)
            glow = QRadialGradient(QPointF(30, 30), 30)
            for stop, opacity in ((0, 152), (0.56, 144), (0.72, 94), (1, 0)):
                light = QColor(self.color)
                light.setAlpha(min(255, round(opacity * intensity)))
                glow.setColorAt(stop, light)
            painter.setBrush(glow)
            painter.drawEllipse(QRectF(0, 0, 60, 60))

            lens = QRadialGradient(QPointF(24, 23), 30)
            lens.setColorAt(0, self.color.lighter(113 + round(10 * self.breath)))
            lens.setColorAt(1, self.color.darker(125))
            painter.setBrush(lens)
            painter.drawEllipse(QRectF(12.5, 12.5, 35, 35))

            rim = self.color.lighter(146)
            rim.setAlpha(min(255, round(141 + 54 * self.breath + 56 * self.pulse)))
            painter.setPen(QPen(rim, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(self.corners)


class FocusIndicator(QWidget):
    opened = Signal()
    correction_requested = Signal()
    delegation_requested = Signal()
    moved = Signal(QPoint)

    def __init__(self) -> None:
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle(tr("专注指示灯"))
        self.setAccessibleName(tr("展开专注详情"))
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setFixedSize(278, 76)
        self._press: QPoint | None = None
        self._origin = QPoint()
        self._dragging = False
        self.setStyleSheet("""
            QFrame#focusSignal {
                background: #1b2420;
                border: 1px solid #3b4b43;
                border-radius: 14px;
            }
            FocusIndicator:focus QFrame#focusSignal { border-color: #89c6aa; }
            QLabel { color: #edf5ef; font-size: 14px; font-weight: 600; }
            QLabel[warning="true"] { color: #ffb6b0; }
            QPushButton {
                background: #25332c; border: 1px solid #3b5145; border-radius: 8px;
            }
            QPushButton:hover { background: #30483b; border-color: #618873; }
            QPushButton:focus { border-color: #9bd6b9; }
            QPushButton:pressed { background: #3b5647; }
            QLabel#requestCount {
                color: #122c22; background: #9ee6bf; border-radius: 9px;
                border: 1px solid #1b2420; font-size: 11px; font-weight: 700;
            }
            QLabel#requestCount[state="failed"] { background: #f6ca82; }
            QLabel#requestCount[state="running"] { background: #bed3c9; }
        """)
        card = QFrame(objectName="focusSignal")
        row = QHBoxLayout(card)
        row.setContentsMargins(8, 8, 10, 8)
        row.setSpacing(8)
        self.lamp = SignalLamp()
        self.breath = QVariantAnimation(self)
        self.breath.setDuration(3600)
        self.breath.setStartValue(0.0)
        self.breath.setEndValue(1.0)
        self.breath.setLoopCount(-1)
        self.breath.valueChanged.connect(self._set_breath)
        self.pulse = QVariantAnimation(self)
        self.pulse.setDuration(1400)
        self.pulse.setKeyValueAt(0.0, 0.0)
        self.pulse.setKeyValueAt(0.35, 1.0)
        self.pulse.setKeyValueAt(1.0, 0.0)
        self.pulse.valueChanged.connect(self._set_pulse)
        row.addWidget(self.lamp)
        self.status = QLabel()
        self.status.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        row.addWidget(self.status, 1)
        shortcuts = QHBoxLayout()
        shortcuts.setSpacing(4)
        self.correction_button = self._shortcut_button("edit", tr("修正主任务"))
        self.correction_button.clicked.connect(self.correction_requested.emit)
        shortcuts.addWidget(self.correction_button)
        self.delegation_button = self._shortcut_button("delegation", tr("提交委托"))
        self.delegation_button.clicked.connect(self.delegation_requested.emit)
        shortcuts.addWidget(self.delegation_button)
        row.addLayout(shortcuts)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(card)
        self.request_count = QLabel(self, objectName="requestCount")
        self.request_count.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.request_count.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.request_count.setFixedSize(18, 18)
        self.request_count.hide()

    def set_delegation_notice(self, state: str, count: int) -> None:
        """Provide a quiet update without replacing the lamp's focus state."""
        title = tr("提交委托")
        if state == "ready":
            title = tr("{0} 条委托可查看", count)
        elif state == "failed":
            title = tr("{0} 条委托失败", count)
        elif state == "running":
            title = tr("{0} 条委托处理中", count)
        self.delegation_button.setToolTip(title)
        self.delegation_button.setAccessibleName(title)
        badge = self.request_count
        if badge.property("state") != state:
            badge.setProperty("state", state)
            badge.style().unpolish(badge)
            badge.style().polish(badge)
        badge.setText({"failed": "!", "running": "…"}.get(state, str(count) if count < 10 else "9+"))
        badge.setVisible(bool(count))
        if count:
            self._position_notice()

    def _position_notice(self) -> None:
        corner = self.delegation_button.mapTo(self, self.delegation_button.rect().topRight())
        self.request_count.move(corner - QPoint(10, 8))

    def _shortcut_button(self, glyph: str, title: str) -> QPushButton:
        button = QPushButton(self)
        button.setIcon(icon(glyph, "#d0e7d9", 17))
        button.setIconSize(QSize(17, 17))
        button.setFixedSize(32, 34)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setToolTip(title)
        button.setAccessibleName(title)
        return button

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._position_notice()
        self.breath.start()

    def hideEvent(self, event) -> None:
        self.breath.stop()
        self.pulse.stop()
        self._set_pulse(0.0)
        super().hideEvent(event)

    def keyPressEvent(self, event) -> None:
        if self.hasFocus() and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.opened.emit()
            event.accept()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._press = event.globalPosition().toPoint()
            self._origin = self.pos()
            self._dragging = False
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._press is None or not event.buttons() & Qt.MouseButton.LeftButton:
            super().mouseMoveEvent(event)
            return
        delta = event.globalPosition().toPoint() - self._press
        if self._dragging or delta.manhattanLength() >= QApplication.startDragDistance():
            self._dragging = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.move(self._origin + delta)
        event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton or self._press is None:
            super().mouseReleaseEvent(event)
            return
        point = event.globalPosition().toPoint()
        self._press = None
        event.accept()
        if self._dragging:
            self._dragging = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            self._place(self.pos(), QApplication.screenAt(point) or self.screen())
            self.moved.emit(self.pos())
        elif self.rect().contains(event.position().toPoint()):
            self.opened.emit()

    def present(self, message: str, color: str, *, warning: bool = False) -> None:
        self.lamp.color = QColor(color)
        self.lamp.update()
        if self.status.property("warning") != warning:
            self.status.setProperty("warning", warning)
            self.status.style().unpolish(self.status)
            self.status.style().polish(self.status)
        self.status.setText(message)
        self.setAccessibleDescription(message)
        self.setToolTip(tr("{0} · 拖动移动，点击展开", message))

    def attention(self) -> None:
        self.pulse.stop()
        self.pulse.start()

    def _set_pulse(self, value: float) -> None:
        self.lamp.pulse = value
        self.lamp.update()

    def _set_breath(self, phase: float) -> None:
        self.lamp.breath = (1 - cos(tau * phase)) / 2
        self.lamp.update()

    def _place(self, position: QPoint, screen) -> None:
        if screen is not None:
            area = screen.availableGeometry()
            x = max(area.left(), min(position.x(), area.right() + 1 - self.width()))
            y = max(area.top(), min(position.y(), area.bottom() + 1 - self.height()))
            self.move(x, y)

    def dock_on(self, screen, position: QPoint | None = None) -> None:
        if position is not None:
            target = QApplication.screenAt(position + self.rect().center())
            if target is not None:
                self._place(position, target)
                return
        if screen is not None:
            area = screen.availableGeometry()
            self._place(QPoint(area.right() + 1 - self.width() - 16,
                               area.bottom() + 1 - self.height() - 16), screen)
