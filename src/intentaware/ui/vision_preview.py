"""Whole-display recognition, a quiet status window and on-demand details."""

from concurrent.futures import Future, ThreadPoolExecutor
import ctypes
import os
import sys
from time import monotonic

from PySide6.QtCore import QEvent, QSignalBlocker, Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from intentaware.activity.vision import (
    ChangeGate, analysis_prompt, assess_image, fingerprint, vision_config,
)
from intentaware.contracts import ActivityLabel
from intentaware.localization import tr
from intentaware.nlp.errors import NlpError
from intentaware.nlp.llm import OpenAICompatibleClient

from .focus_indicator import FocusIndicator
from .window import CLASSIFICATIONS, PAGES


class VisionPreview(QDialog):
    def __init__(self, session, workbench) -> None:
        super().__init__(None, Qt.WindowType.Tool)
        self.setWindowTitle(tr("专注悬浮窗"))
        self.resize(590, 440)
        self.setStyleSheet("""
            QDialog { background: #f5f7fb; color: #192a40; }
            QLabel#outcome { background: #e6eef9; color: #173451; border-radius: 10px;
                padding: 12px; font-size: 14px; font-weight: 600; }
            QPushButton { padding: 7px 10px; border: 1px solid #bbcce0; border-radius: 7px;
                color: #173451; background: #ffffff; }
            QPushButton:hover { background: #e9f3ff; }
            QPushButton:disabled { color: #768398; background: #eff2f6; }
            QPushButton#primary { color: white; background: #2458a0; border-color: #2458a0; }
        """)
        self.session, self.workbench = session, workbench
        self.gate = ChangeGate()
        self.indicator = FocusIndicator()
        self.indicator.opened.connect(self.open_panel)
        self.image = QImage()
        self.prompt = ""
        self.config = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="visual-model")
        self.pending: Future | None = None
        self.generation = 0
        self.last_goal = ()
        self.last_label = None
        self.alert = False
        self.exiting = False
        self.auto = False
        self.user32 = None
        self.hotkey = False
        self.handle = 0
        self.pages_docked = False

        self.source = QComboBox()
        self.source.setAccessibleName(tr("要分析的显示器"))
        self.mode = QComboBox()
        self.mode.setAccessibleName(tr("识别模式"))
        self.mode.addItems([tr("手动"), tr("自动")])
        self.start = QPushButton()
        self.start.setObjectName("primary")
        self.start.clicked.connect(self._begin)
        self.settings = QPushButton(tr("视觉模型"))
        self.settings.clicked.connect(self._configure)
        self.save_image = QPushButton(tr("保存截图"))
        self.save_image.clicked.connect(self._save)
        self.copy_prompt = QPushButton(tr("复制分析指令"))
        self.copy_prompt.clicked.connect(self._copy)
        workbench_button = QPushButton(tr("打开工作台"))
        workbench_button.clicked.connect(self._restore)
        self.navigation = QComboBox()
        self.navigation.setAccessibleName(tr("展开内容"))
        self.navigation.addItems([tr("视觉识别试用"), *(tr(page[0]) for page in PAGES)])
        self.navigation.currentIndexChanged.connect(self._switch_view)
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.summary = QLabel(tr("等待分析"))
        self.summary.setObjectName("outcome")
        self.summary.setTextFormat(Qt.TextFormat.PlainText)
        self.summary.setWordWrap(True)
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)

        controls = QHBoxLayout()
        for widget in (self.source, self.mode, self.start, self.settings):
            controls.addWidget(widget)
        actions = QHBoxLayout()
        for widget in (self.save_image, self.copy_prompt):
            actions.addWidget(widget)
        analysis = QWidget()
        analysis_layout = QVBoxLayout(analysis)
        analysis_layout.addLayout(controls)
        analysis_layout.addWidget(self.summary)
        analysis_layout.addWidget(self.status)
        analysis_layout.addWidget(self.preview, 1)
        analysis_layout.addLayout(actions)
        dock = QWidget()
        dock.setStyleSheet(workbench.styleSheet())
        self.dock_layout = QVBoxLayout(dock)
        self.dock_layout.setContentsMargins(0, 0, 0, 0)
        self.views = QStackedWidget()
        self.views.addWidget(analysis)
        self.views.addWidget(dock)
        header = QHBoxLayout()
        header.addWidget(self.navigation, 1)
        header.addWidget(workbench_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.addLayout(header)
        layout.addWidget(self.views)

        self.timer = QTimer(self, interval=1000)
        self.timer.timeout.connect(self._sample)
        self.delay = QTimer(self, singleShot=True)
        self.delay.timeout.connect(self._start_capture)
        self.results = QTimer(self, interval=160)
        self.results.timeout.connect(self._poll_result)
        self._refresh_displays()
        self.source.currentIndexChanged.connect(self._reset)
        self.mode.currentIndexChanged.connect(self._mode_changed)
        app = QApplication.instance()
        app.screenAdded.connect(self._refresh_displays)
        app.screenRemoved.connect(self._refresh_displays)
        workbench.installEventFilter(self)
        workbench.pages.currentChanged.connect(self._sync_page)
        self._mode_changed()

    def eventFilter(self, watched, event) -> bool:
        if watched is self.workbench:
            if event.type() == QEvent.Type.WindowStateChange:
                if self.workbench.isMinimized():
                    self.hide()
                    self._show_indicator()
                else:
                    self.indicator.hide()
                    self._undock_pages()
            elif event.type() == QEvent.Type.Close:
                self.shutdown()
        return super().eventFilter(watched, event)

    def open_panel(self) -> None:
        self.delay.stop()
        self.gate.pause()
        self.alert = False
        self.show()
        self.raise_()
        self.activateWindow()
        self._update_indicator()
        if not self.hotkey and sys.platform == "win32":
            self.user32 = ctypes.WinDLL("user32", use_last_error=True)
            self.user32.RegisterHotKey.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_uint, ctypes.c_uint)
            self.user32.UnregisterHotKey.argtypes = (ctypes.c_void_p, ctypes.c_int)
            self.handle = int(self.winId())
            self.hotkey = bool(self.user32.RegisterHotKey(self.handle, 1, 0x4003, 0x77))

    def _restore(self) -> None:
        self._undock_pages()
        self.hide()
        self.workbench.showNormal()
        self.workbench.raise_()
        self.workbench.activateWindow()

    def _switch_view(self, selection: int) -> None:
        if selection == 0:
            self.views.setCurrentIndex(0)
            return
        if not self.pages_docked:
            self.workbench.showMinimized()
            self.dock_layout.addWidget(self.workbench.pages, 1)
            self.dock_layout.addWidget(self.workbench.page_footer)
            self.pages_docked = True
        self.workbench._show_page(selection - 1)
        self.views.setCurrentIndex(1)
        self.show()

    def _sync_page(self, page: int) -> None:
        if self.pages_docked and self.views.currentIndex():
            with QSignalBlocker(self.navigation):
                self.navigation.setCurrentIndex(page + 1)

    def _undock_pages(self) -> None:
        if self.pages_docked:
            self.pages_docked = False
            with QSignalBlocker(self.navigation):
                self.navigation.setCurrentIndex(0)
            self.views.setCurrentIndex(0)
            self.workbench.page_layout.insertWidget(1, self.workbench.pages, 1)
            self.workbench.page_layout.insertWidget(2, self.workbench.page_footer)

    def _show_indicator(self) -> None:
        self._update_indicator()
        self.indicator.dock_on(self.source.currentData() or QApplication.primaryScreen())
        self.indicator.show()

    def _update_indicator(self) -> None:
        if self.alert:
            self.indicator.present(tr("可能分神"), "#ffad79")
        elif self.pending is not None:
            self.indicator.present(tr("正在分析"), "#81c4ff")
        elif self.config is None and not self.image.isNull():
            self.indicator.present(tr("截图待分析"), "#81c4ff")
        elif self.auto:
            self.indicator.present(tr("专注监测"), "#72d9be")
        else:
            self.indicator.present(tr("手动待命"), "#a6b8cf")

    def _refresh_displays(self, *_args) -> None:
        self.source.blockSignals(True)
        self.source.clear()
        for number, screen in enumerate(QApplication.screens(), start=1):
            self.source.addItem(tr("显示器 {0} · {1}", number, screen.name()), screen)
        self.source.blockSignals(False)
        self._reset()

    def _reset(self, *_args) -> None:
        self.auto = False
        self.timer.stop()
        self.delay.stop()
        self.generation += 1
        self.gate = ChangeGate()
        self.alert = False
        self.last_label = None
        self.image = QImage()
        self.prompt = ""
        self.preview.clear()
        self.summary.setText(tr("等待分析"))
        self.save_image.setEnabled(False)
        self.copy_prompt.setEnabled(False)
        self.start.setEnabled(self.source.count() > 0)
        self._update_indicator()

    def _mode_changed(self, *_args) -> None:
        self._reset()
        self.start.setText(tr("开始自动识别") if self.mode.currentIndex() else tr("2 秒后截图"))
        self.status.setText(tr("模型就绪") if self.config else tr("可配置视觉模型，或把截图发到 ChatGPT 试判。"))

    def _configure(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("视觉模型"))
        layout = QFormLayout(dialog)
        url = QLineEdit(self.config.base_url if self.config else os.getenv("INTENTAWARE_VISION_BASE_URL", ""))
        url.setPlaceholderText("http://localhost:11434/v1")
        model = QLineEdit(self.config.model if self.config else os.getenv("INTENTAWARE_VISION_MODEL", ""))
        key = QLineEdit(self.config.api_key if self.config else os.getenv("INTENTAWARE_VISION_API_KEY", ""))
        key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow(tr("模型地址"), url)
        layout.addRow(tr("模型名称"), model)
        layout.addRow("API key", key)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if not dialog.exec():
            return
        try:
            config = vision_config(url.text(), model.text(), key.text())
        except ValueError as error:
            self.status.setText(str(error))
            return
        answer = QMessageBox.question(
            self, tr("允许视觉分析"),
            tr("启用后，试用版会将选定显示器截图和主任务发送到 {0}。自动模式也适用。你同意吗？", config.base_url),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.config = config
            self._mode_changed()

    def _begin(self) -> None:
        if self.mode.currentIndex() and self.config is not None and not self._goal():
            self.status.setText(tr("先在工作台填写主任务。"))
            return
        self.gate = ChangeGate()
        self.auto = bool(self.mode.currentIndex())
        self.workbench.showMinimized()
        self.hide()
        self._show_indicator()
        self.delay.start(2000)

    def nativeEvent(self, event_type, message):
        if event_type == b"windows_generic_MSG":
            from ctypes.wintypes import MSG

            event = MSG.from_address(int(message))
            if event.message == 0x0312 and event.wParam == 1:
                self.mode.setCurrentIndex(0)
                self._begin()
                self.delay.start(300)
                return True, 0
        return super().nativeEvent(event_type, message)

    def _start_capture(self) -> None:
        if self.auto:
            self._sample()
            self.timer.start()
        else:
            self._prepare(self._grab(), manual=True)

    def _grab(self) -> QImage:
        screen = self.source.currentData()
        return screen.grabWindow(0).toImage() if screen in QApplication.screens() else QImage()

    def _sample(self) -> None:
        if not self.workbench.isMinimized() or self.isVisible() or self.pending is not None:
            self.gate.pause()
            return
        image = self._grab()
        if image.isNull():
            self.gate.pause()
            return
        frame = fingerprint(image)
        if max(frame) < 9:
            self.gate.pause()
        elif self.gate.update(frame, monotonic()):
            self._prepare(image)

    def _goal(self) -> tuple[str, ...]:
        goal = self.session.goal
        return (goal.id, goal.title, goal.next_step) if goal else ()

    def _prepare(self, image: QImage, *, manual: bool = False) -> None:
        if image.isNull():
            self.status.setText(tr("截图失败，请确认显示器已连接。"))
            self.open_panel()
            return
        self.image = image
        goal = self._goal()
        self.prompt = analysis_prompt(*goal[1:] if goal else ("", ""))
        self.preview.setPixmap(QPixmap.fromImage(image).scaled(
            540, 240, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation,
        ))
        self.save_image.setEnabled(True)
        self.copy_prompt.setEnabled(True)
        if self.config and goal and self.pending is None:
            if goal != self.last_goal:
                self.last_label = None
                self.alert = False
            self.last_goal = goal
            self.request = (self.generation, goal)
            self.pending = self.executor.submit(assess_image, image, self.prompt, OpenAICompatibleClient(self.config))
            self.results.start()
            self.summary.setText(tr("正在分析"))
            self._update_indicator()
        elif self.pending is None:
            self.summary.setText(tr("截图待分析"))
            self.status.setText(tr("已准备好截图，请预览后选择是否分享。") if goal else tr("先在工作台填写主任务。"))
            self._update_indicator()
        if manual:
            self.open_panel()

    def _poll_result(self) -> None:
        if self.pending is None or not self.pending.done():
            return
        pending, self.pending = self.pending, None
        self.results.stop()
        if self.request == (self.generation, self._goal()):
            try:
                result = pending.result()
            except (NlpError, ValueError, OSError):
                self.summary.setText(tr("视觉分析暂不可用"))
                self.status.setText(tr("检查模型地址、密钥及模型是否支持图像。"))
            else:
                self.alert = (result.label == ActivityLabel.OPTIONAL_EXPLORATION
                              and self.last_label != result.label and not self.isVisible())
                self.last_label = result.label
                self.summary.setText(f"{tr(CLASSIFICATIONS[result.label])}\n{result.activity}")
                self.status.setText(result.evidence)
        elif self.last_goal != self._goal():
            self.gate = ChangeGate()
        self._update_indicator()

    def _copy(self) -> None:
        QApplication.clipboard().setText(self.prompt)
        self.status.setText(tr("分析指令已复制。"))

    def _save(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr("保存截图"), "intentaware-vision.png", "PNG (*.png)")
        if path and not self.image.save(path, "PNG"):
            self.status.setText(tr("无法保存截图，请换一个可写目录。"))

    def shutdown(self) -> None:
        if self.exiting:
            return
        self.exiting = True
        self._undock_pages()
        self._reset()
        self.results.stop()
        self.executor.shutdown(wait=False, cancel_futures=True)
        if self.hotkey:
            self.user32.UnregisterHotKey(self.handle, 1)
            self.hotkey = False
        self.indicator.close()
        self.close()

    def closeEvent(self, event) -> None:
        self._undock_pages()
        super().closeEvent(event)
