"""Search and read delivered delegations without contacting a model."""

from datetime import datetime
from html import escape
from sqlite3 import Error as SQLiteError

from PySide6.QtCore import QSignalBlocker, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics
from PySide6.QtWidgets import (
    QApplication, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QSizePolicy, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QVBoxLayout,
)

from intentaware.delegation import DelegationDraft
from intentaware.localization import tr

from .answer_view import AnswerView, SEARCH_MODES, answer_text
from .theme import DARK, LIGHT, apply_theme


PAGE_SIZE = 30


class _HistoryRow(QStyledItemDelegate):
    """Draw the question above a quieter timestamp and goal, preserving native selection."""

    def __init__(self, parent, appearance: str):
        super().__init__(parent)
        self.colors = DARK if appearance == "dark" else LIGHT

    def sizeHint(self, option, index):
        return QSize(0, max(60, 2 * option.fontMetrics.height() + 20))

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        question, _, subtitle = index.data(Qt.ItemDataRole.DisplayRole).partition("\n")
        opt.text = ""
        opt.widget.style().drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)
        painter.save()
        rect = opt.rect.adjusted(11, 8, -11, -8)
        rect.setHeight(rect.height() // 2)
        for text, color, size in ((question, "text", 13), (subtitle, "muted", 12)):
            font = QFont(opt.font)
            font.setPixelSize(size)
            if color == "text":
                font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.setPen(QColor(self.colors[color]))
            line = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, rect.width())
            painter.drawText(rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, line)
            rect.translate(0, rect.height())
        painter.restore()


def _label(role: str) -> QLabel:
    label = QLabel()
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setProperty("role", role)
    label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    return label


def _button(caption: str, action) -> QPushButton:
    button = QPushButton(tr(caption))
    button.setAutoDefault(False)
    button.clicked.connect(action)
    return button


class HistoryDialog(QDialog):
    def __init__(self, parent, session, appearance: str) -> None:
        super().__init__(parent)
        self.session = session
        self.setWindowTitle(tr("委托历史"))
        self.resize(860, 536)
        self.setMinimumSize(640, 408)
        self.page = 0
        self.rows = []
        apply_theme(self, appearance)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)
        column = QVBoxLayout()
        column.setSpacing(9)
        self.search = QLineEdit(placeholderText=tr("搜索任务、问题、答案或模型"))
        self.search.setAccessibleName(self.search.placeholderText())
        self.search.setClearButtonEnabled(True)
        self.debounce = QTimer(self, singleShot=True, interval=150)
        self.debounce.timeout.connect(lambda: self._load(0))
        self.search.textChanged.connect(lambda: self.debounce.start())
        self.search.returnPressed.connect(lambda: self._load(0))
        column.addWidget(self.search)
        self.items = QListWidget()
        self.items.setObjectName("historyItems")
        self.items.setItemDelegate(_HistoryRow(self.items, appearance))
        self.items.setAccessibleName(tr("委托历史"))
        self.items.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.items.currentRowChanged.connect(self._show_row)
        column.addWidget(self.items, 1)
        pagination = QHBoxLayout()
        self.previous = _button("上一页", lambda: self._load(self.page - 1))
        self.next_page = _button("下一页", lambda: self._load(self.page + 1))
        self.page_number = QLabel()
        pagination.addWidget(self.previous)
        pagination.addStretch()
        pagination.addWidget(self.page_number)
        pagination.addStretch()
        pagination.addWidget(self.next_page)
        column.addLayout(pagination)
        layout.addLayout(column, 4)
        card = QFrame(objectName="card")
        details = QVBoxLayout(card)
        details.setContentsMargins(16, 16, 16, 14)
        details.setSpacing(10)
        self.title = _label("heading")
        self.title.setWordWrap(True)
        self.metadata = _label("muted")
        self.metadata.setWordWrap(True)
        details.addWidget(self.title)
        details.addWidget(self.metadata)
        self.answer = AnswerView()
        self.answer.open_failed.connect(self._message)
        details.addWidget(self.answer, 1)
        self.empty = _label("body")
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setWordWrap(True)
        details.addWidget(self.empty, 1)
        actions = QHBoxLayout()
        self.remove = _button("删除", self._remove)
        self.remove.setProperty("quiet", True)
        actions.addWidget(self.remove)
        self.feedback = _label("muted")
        self.feedback.setWordWrap(True)
        actions.addWidget(self.feedback, 1)
        self.copy = _button("复制答案", self._copy)
        self.copy.setProperty("primary", True)
        actions.addWidget(self.copy)
        details.addLayout(actions)
        layout.addWidget(card, 6)
        self._load(0)
        self.search.setFocus()

    def _load(self, page: int, select: int = 0) -> None:
        self.debounce.stop()
        term = self.search.text().strip()
        try:
            entries = self.session.store.answer_history(term, limit=PAGE_SIZE + 1, offset=page * PAGE_SIZE)
        except SQLiteError:
            self._message(tr("无法读取委托历史。"))
            return
        if not entries and page > 0:
            self._load(page - 1, PAGE_SIZE - 1)
            return
        self.page = page
        self.rows = entries[:PAGE_SIZE]
        more = len(entries) > PAGE_SIZE
        self.previous.setEnabled(page > 0)
        self.next_page.setEnabled(more)
        self.page_number.setText(str(page + 1))
        for control in (self.previous, self.page_number, self.next_page):
            control.setVisible(page > 0 or more)
        with QSignalBlocker(self.items):
            self.items.clear()
            for job, goal in self.rows:
                question = DelegationDraft.parse_question(job.question).question
                stamp = datetime.fromisoformat(job.created_at).astimezone().strftime("%Y-%m-%d %H:%M")
                item = QListWidgetItem(f"{' '.join(question.split())}\n{stamp}   ·   {' '.join(goal.split())}")
                item.setToolTip(f"<p>{escape(question)}</p><p>{escape(goal)}</p>")
                self.items.addItem(item)
            self.items.setCurrentRow(min(select, len(self.rows) - 1))
        self.empty.setText(tr("没有匹配的记录") if term else tr("还没有已交付的委托"))
        self._show_row(self.items.currentRow())

    def _show_row(self, index: int) -> None:
        selected = 0 <= index < len(self.rows)
        for control in (self.answer, self.title, self.metadata, self.copy, self.remove):
            control.setVisible(selected)
        self.empty.setVisible(not selected)
        self.feedback.clear()
        if not selected:
            self.answer.display(None)
            self.title.clear()
            self.metadata.clear()
            return
        job, goal = self.rows[index]
        question = DelegationDraft.parse_question(job.question).question
        self.title.setText(question if len(question) <= 96 else question[:95] + "…")
        self.title.setToolTip(f"<p>{escape(job.question)}</p>")
        mode = tr(SEARCH_MODES.get(job.search_provider, ""))
        details = "  ·  ".join(value for value in (goal, mode, job.model) if value)
        self.metadata.setToolTip(f"<p>{escape(details)}</p>")
        self.metadata.setText(details if len(details) <= 110 else details[:109] + "…")
        self.answer.display(job)

    def _message(self, message: str) -> None:
        self.feedback.setText(message)

    def _copy(self) -> None:
        index = self.items.currentRow()
        if index >= 0:
            job, _ = self.rows[index]
            QApplication.clipboard().setText(answer_text(job))
            self._message(tr("答案和来源已复制。") if job.result.sources else tr("答案已复制。"))

    def _remove(self) -> None:
        if self.debounce.isActive():
            self._load(0)
            return
        index = self.items.currentRow()
        if index < 0:
            return
        job, _ = self.rows[index]
        if QMessageBox.question(
            self, tr("删除委托记录"), tr("确定从本机删除这条问题、答案和来源吗？此操作无法撤销。"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No,
        ) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.session.remove_history_item(job.id)
        except SQLiteError:
            self._message(tr("无法删除委托记录。"))
            return
        self._load(self.page, index)
