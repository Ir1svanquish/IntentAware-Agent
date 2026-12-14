"""Whole-display recognition, a quiet status window and on-demand details."""

from concurrent.futures import Future, ThreadPoolExecutor
import ctypes
from sqlite3 import Error as SQLiteError
import sys
from threading import Event
from time import monotonic

from PySide6.QtCore import QEvent, QPoint, QRect, QSignalBlocker, QSize, Qt, QTimer
from PySide6.QtGui import QImage, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget,
)

from intentaware.activity.vision import (
    ALERT_SETTING, AUTO_REQUEST_INTERVAL, VISION_ALLOWED_APPS, ChangeGate, ForegroundGate, IdleWatch,
    RecentViews, VisualAssessment, alert_preferences, analysis_prompt, assess_image, automatic_model_image,
    fingerprint, model_analysis_prompt, view_key, vision_app_key,
)
from intentaware.activity.models import CaptureResult
from intentaware.activity.observer import is_private_snapshot
from intentaware.activity.vision_codex import CodexVision
from intentaware.codex_cli import find_codex_executable
from intentaware.contracts import ActivityLabel, JobStatus
from intentaware.localization import tr
from intentaware.nlp.errors import NlpError
from intentaware.nlp.llm import OpenAICompatibleClient
from intentaware.nlp.local import classify_matching_foreground

from .focus_indicator import FocusIndicator
from .theme import apply_theme, set_activity_text
from .window import CLASSIFICATIONS, DELEGATION, SETTINGS, WORKBENCH


INDICATOR_POSITION = "focus_indicator_position"
CAPTURE_SHORTCUT = "capture_shortcut"
DEFAULT_CAPTURE_SHORTCUT = "Ctrl+Alt+F8"
LAMP_STATES = {
    ActivityLabel.DIRECT_PROGRESS: ("专注推进", "#82d4aa"),
    ActivityLabel.NECESSARY_PREPARATION: ("必要准备", "#efc779"),
    ActivityLabel.OPTIONAL_EXPLORATION: ("可能分神", "#f87871"),
    ActivityLabel.UNCLEAR: ("线索不足", "#84908b"),
}


def _native_hotkey(binding: str) -> tuple[str, int, int]:
    sequence = QKeySequence.fromString(binding, QKeySequence.SequenceFormat.PortableText)
    if sequence.count() != 1:
        raise ValueError
    key = sequence[0].key().value
    modifiers = sequence[0].keyboardModifiers()
    ctrl, alt, shift = (Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.AltModifier,
                        Qt.KeyboardModifier.ShiftModifier)
    if not modifiers & (ctrl | alt) or modifiers & ~(ctrl | alt | shift):
        raise ValueError
    if Qt.Key.Key_F1.value <= key <= Qt.Key.Key_F11.value:
        key = 0x70 + key - Qt.Key.Key_F1.value
    elif not (0x30 <= key <= 0x39 or 0x41 <= key <= 0x5A):
        raise ValueError
    flags = 0x4000 | (0x01 if modifiers & alt else 0) | (0x02 if modifiers & ctrl else 0) | (0x04 if modifiers & shift else 0)
    return sequence.toString(QKeySequence.SequenceFormat.PortableText), flags, key


class _ScreenPreview(QLabel):
    def sizeHint(self) -> QSize:
        # The layout sizes the thumbnail, never the other way around.
        return QSize(0, self.minimumHeight())

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()


class VisionPreview(QDialog):
    def __init__(self, session, workbench) -> None:
        super().__init__(None, Qt.WindowType.Tool)
        self.setWindowTitle(tr("专注悬浮窗"))
        screen = self.screen()
        height = min(640, screen.availableGeometry().height() - 60) if screen else 535
        self.resize(620, height)
        self._expanded_height: int | None = None
        apply_theme(self, workbench.appearance)
        workbench.appearance_changed.connect(lambda appearance: apply_theme(self, appearance))
        self.session, self.workbench = session, workbench
        self.gate = ChangeGate()
        self.foreground = ForegroundGate()
        self.local_context: tuple[str, str] | None = None
        self.last_model_started = float("-inf")
        self.analysis_started = 0.0
        self.analysis_seconds = 0
        self.request_context: tuple[str, str] | None = None
        self.request_key: bytes | None = None
        self.recent = RecentViews()
        self.idle_watch = IdleWatch()
        self.idle_warning = False
        self.idle_minutes, self.sound_enabled = alert_preferences(session.store.get_setting(ALERT_SETTING))
        self.last_sound = float("-inf")
        self.allowed_apps = set(session.store.get_setting(VISION_ALLOWED_APPS, []))
        self.outside_allowlist = False
        self._foreground_app = lambda: ""
        self._observe_front = lambda: CaptureResult(None, "unavailable")
        self._idle_seconds = lambda: None
        if sys.platform == "win32" and QApplication.platformName() == "windows":
            from intentaware.activity.observer import WindowsForegroundObserver

            observer = WindowsForegroundObserver()
            self._foreground_app = observer.foreground_app
            self._observe_front = observer.capture
            self._idle_seconds = observer.idle_seconds
        workbench.vision_panel_requested.connect(self.open_panel)
        workbench.vision_allowlist_changed.connect(self._set_allowed_apps)
        workbench.vision_start_requested.connect(self.start_focus)
        workbench.vision_alert_settings_changed.connect(self._set_alert_settings)
        self.indicator = FocusIndicator()
        position = session.store.get_setting(INDICATOR_POSITION)
        self.indicator_position = (QPoint(*position) if isinstance(position, list) and len(position) == 2
                                   and all(type(value) is int for value in position) else None)
        self.indicator.opened.connect(self._open_details)
        self.indicator.correction_requested.connect(self._open_correction)
        self.indicator.delegation_requested.connect(self._open_delegation)
        self.indicator.moved.connect(self._remember_indicator_position)
        self._seen_jobs = {job.id for job in session.jobs if job.status == JobStatus.DELIVERED
                           and job.id in session.restored_ids}
        self._notice_job: str | None = None
        workbench.delegation_changed.connect(self._sync_delegation_notice)
        self.image = QImage()
        self.prompt = ""
        self.config = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="visual-model")
        self.pending: Future | None = None
        self.cancel_request = Event()
        self.generation = 0
        self.last_goal = None
        self.last_label = None
        self.alert = False
        self.problem = False
        self.exiting = False
        self.auto = False
        self.user32 = None
        self.hotkey_id: int | None = None
        try:
            self.shortcut = _native_hotkey(session.store.get_setting(CAPTURE_SHORTCUT, DEFAULT_CAPTURE_SHORTCUT))[0]
        except (TypeError, ValueError):
            self.shortcut = DEFAULT_CAPTURE_SHORTCUT
        self.handle = 0
        self.pages_docked = False

        self.source = QComboBox()
        self.source.setMinimumContentsLength(13)
        self.source.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.source.setAccessibleName(tr("要分析的显示器"))
        self.mode = QComboBox()
        self.mode.setAccessibleName(tr("识别模式"))
        self.mode.addItems([tr("手动"), tr("自动")])
        self.mode.setCurrentIndex(1)
        workbench.vision_mode_changed.connect(self.mode.setCurrentIndex)
        self.start = QPushButton()
        self.start.setProperty("primary", True)
        self.start.clicked.connect(self._begin)
        self.settings = QPushButton(tr("模型设置"))
        self.settings.clicked.connect(self._open_model_settings)
        self.save_image = QPushButton(tr("保存截图"))
        self.save_image.clicked.connect(self._save)
        self.copy_prompt = QPushButton(tr("复制分析指令"))
        self.copy_prompt.clicked.connect(self._copy)
        self.retry = QPushButton(tr("重试分析"))
        self.retry.setProperty("primary", True)
        self.retry.setAutoDefault(False)
        self.retry.clicked.connect(self._retry_analysis)
        self.retry.hide()
        workbench_button = QPushButton(tr("打开工作台"))
        workbench_button.clicked.connect(self._restore)
        self.collapse_button = QPushButton(tr("收起"))
        self.collapse_button.setToolTip(tr("收起悬浮窗 (Esc)"))
        self.collapse_button.clicked.connect(self.reject)
        self.collapse_button.setAutoDefault(False)
        self.navigation = QComboBox()
        self.navigation.setAccessibleName(tr("展开内容"))
        self.navigation.addItems([tr("专注详情"), *workbench.page_titles])
        self.navigation.currentIndexChanged.connect(self._switch_view)
        self.preview = _ScreenPreview()
        self.preview.setObjectName("screenPreview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumHeight(112)
        self.preview.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.preview.installEventFilter(self)
        self.goal_context = QLabel()
        self.goal_context.setObjectName("focusContext")
        self.goal_context.setTextFormat(Qt.TextFormat.PlainText)
        self.goal_context.setWordWrap(True)
        self.summary = QLabel(tr("等待分析"))
        self.summary.setObjectName("focusOutcome")
        self.summary.setTextFormat(Qt.TextFormat.PlainText)
        self.summary.setWordWrap(True)
        self.model_warning = QLabel(tr("视觉模型未配置"))
        self.model_warning.setObjectName("focusModelWarning")
        self.model_warning.setWordWrap(True)
        self.idle_notice = QLabel(tr("长时间无操作 · 可能分神"))
        self.idle_notice.setObjectName("focusModelWarning")
        self.idle_notice.hide()
        self.manual_shortcut_hint = QLabel()
        self.manual_shortcut_hint.setProperty("role", "shortcut")
        self.status = QLabel()
        self.status.setProperty("role", "body")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.status.hide()

        control_card = QFrame(objectName="focusControls")
        controls = QVBoxLayout(control_card)
        controls.setContentsMargins(12, 10, 12, 11)
        controls.setSpacing(9)
        fields = QHBoxLayout()
        for label, widget, stretch in ((tr("显示器"), self.source, 1), (tr("识别模式"), self.mode, 0)):
            field = QVBoxLayout()
            field.setSpacing(4)
            title = QLabel(label)
            title.setProperty("role", "field")
            field.addWidget(title)
            field.addWidget(widget)
            fields.addLayout(field, stretch)
        controls.addLayout(fields)
        primary_actions = QHBoxLayout()
        primary_actions.addWidget(self.settings)
        primary_actions.addWidget(self.model_warning)
        primary_actions.addStretch()
        primary_actions.addWidget(self.manual_shortcut_hint)
        primary_actions.addWidget(self.start)
        controls.addLayout(primary_actions)
        actions = QHBoxLayout()
        for widget in (self.save_image, self.copy_prompt, self.retry):
            actions.addWidget(widget)
        analysis = QWidget(objectName="canvas")
        self.analysis_layout = analysis_layout = QVBoxLayout(analysis)
        analysis_layout.setContentsMargins(0, 0, 0, 0)
        analysis_layout.setSpacing(9)
        analysis_layout.addWidget(control_card)
        analysis_layout.addWidget(self.goal_context)
        analysis_layout.addWidget(self.idle_notice)
        analysis_layout.addWidget(self.summary)
        analysis_layout.addWidget(self.status)
        analysis_layout.addWidget(self.preview, 1)
        # Keep the actions reachable even with several lines of evidence or a small display.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(analysis)
        details = QWidget()
        details_layout = QVBoxLayout(details)
        details_layout.setContentsMargins(0, 0, 0, 0)
        details_layout.setSpacing(9)
        details_layout.addWidget(scroll, 1)
        details_layout.addLayout(actions)
        dock = QWidget()
        self.dock_layout = QVBoxLayout(dock)
        self.dock_layout.setContentsMargins(0, 0, 0, 0)
        self.views = QStackedWidget()
        self.views.addWidget(details)
        self.views.addWidget(dock)
        header = QHBoxLayout()
        header.addWidget(self.navigation, 1)
        header.addWidget(workbench_button)
        header.addWidget(self.collapse_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)
        layout.addLayout(header)
        layout.addWidget(self.views)

        self.timer = QTimer(self, interval=1000)
        self.timer.timeout.connect(self._sample)
        self.delay = QTimer(self, singleShot=True)
        self.delay.timeout.connect(self._start_capture)
        self.manual_delay = QTimer(self, singleShot=True)
        self.manual_delay.timeout.connect(self._capture_once)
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
        self._sync_goal()
        workbench.capture_shortcut_requested.connect(self._save_shortcut)
        self._sync_shortcut()
        workbench.codex_model_changed.connect(self._sync_codex_model)
        workbench.vision_model_changed.connect(self._use_compatible_model)
        workbench.vision_service_requested.connect(self._configure)
        self._use_compatible_model(workbench.model_services.get("vision"))
        self._sync_delegation_notice()

    def eventFilter(self, watched, event) -> bool:
        if watched is self.preview and event.type() == QEvent.Type.Resize and not self.image.isNull():
            self._fit_preview()
        if watched is self.workbench:
            if event.type() == QEvent.Type.WindowStateChange:
                if self.workbench.isMinimized():
                    self.hide()
                    self._show_indicator()
                else:
                    if not self.auto:
                        self.delay.stop()
                    self.manual_delay.stop()
                    self.hide()
                    self.indicator.hide()
                    self._undock_pages()
                    self._sync_delegation_notice()
            elif event.type() == QEvent.Type.Close:
                self.shutdown()
        return super().eventFilter(watched, event)

    def _open_details(self) -> None:
        self.navigation.setCurrentIndex(0)
        self.open_panel()

    def _open_correction(self) -> None:
        self.open_panel()
        self.navigation.setCurrentIndex(WORKBENCH + 1)
        self.workbench._edit_goal()

    def _open_delegation(self) -> None:
        target = self._notice_job
        if target:
            self.workbench.read_answer_button.setChecked(False)
            self.workbench._refresh_jobs(target)
        self.open_panel()
        self.navigation.setCurrentIndex(DELEGATION + 1)
        self._sync_delegation_notice()
        if self.workbench.read_answer_button.isChecked():
            self.workbench.job_result.setFocus()
        else:
            self.workbench.question_input.setFocus()

    def _sync_delegation_notice(self) -> None:
        if self.exiting:
            return
        jobs = self.session.jobs if self.session.delegation_enabled else []
        self._seen_jobs.intersection_update(j.id for j in jobs)
        panel = self.workbench.result_panel
        if panel.isVisible() and not panel.window().isMinimized():
            current = self.workbench._selected_job()
            if current and current.status in (JobStatus.DELIVERED, JobStatus.FAILED):
                self._seen_jobs.add(current.id)
        # READY stays pending until explicit delivery. Only the count is visible.
        self._notice_job = None
        for kind, states in (("ready", (JobStatus.READY, JobStatus.DELIVERED)),
                             ("failed", (JobStatus.FAILED,)), ("running", (JobStatus.RUNNING,))):
            ids = [j.id for j in jobs if j.status in states and j.id not in self._seen_jobs]
            if ids:
                self._notice_job = ids[-1]
                self.indicator.set_delegation_notice(kind, len(ids))
                return
        self.indicator.set_delegation_notice("", 0)

    def reject(self) -> None:
        self._undock_pages()
        super().reject()
        self._update_indicator()

    def keyPressEvent(self, event) -> None:
        if (self.views.currentIndex() == 1 and isinstance(self.focusWidget(), QLineEdit)
                and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)):
            # The editor has handled Return. Do not invoke an unrelated dialog button.
            event.accept()
            return
        super().keyPressEvent(event)

    def open_panel(self) -> None:
        if self.manual_delay.isActive():
            self.manual_delay.stop()
            self._set_status(tr("已取消截图。"))
        self.gate.pause()
        self.alert = False
        self._sync_goal()
        self._fit_details()
        if not self.isVisible():
            anchor = self.indicator.geometry() if self.indicator.isVisible() else None
            screen = (QApplication.screenAt(anchor.center()) if anchor is not None else self.source.currentData())
            screen = screen or QApplication.primaryScreen()
            if screen is not None:
                area = screen.availableGeometry()
                right = anchor.right() if anchor is not None else area.right() - 16
                above = anchor.top() - self.height() - 10 if anchor is not None else area.bottom() - self.height() - 16
                top = anchor.bottom() + 11 if above < area.top() and anchor is not None else above
                self.move(max(area.left(), min(right + 1 - self.width(), area.right() + 1 - self.width())),
                          max(area.top(), min(top, area.bottom() + 1 - self.height())))
        self.show()
        self.raise_()
        self.activateWindow()
        self._update_indicator()

    def register_hotkey(self) -> None:
        if self.user32 is None and sys.platform == "win32" and QApplication.platformName() == "windows":
            self.user32 = ctypes.WinDLL("user32", use_last_error=True)
            self.user32.RegisterHotKey.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_uint, ctypes.c_uint)
            self.user32.UnregisterHotKey.argtypes = (ctypes.c_void_p, ctypes.c_int)
            self.handle = int(self.winId())
            _, modifiers, key = _native_hotkey(self.shortcut)
            if self.user32.RegisterHotKey(self.handle, 1, modifiers, key):
                self.hotkey_id = 1
            self._sync_shortcut()

    def _sync_shortcut(self) -> None:
        hint = (tr("截图 · {0}", self.shortcut) if self.hotkey_id is not None
                else tr("截图快捷键不可用"))
        self.manual_shortcut_hint.setText(hint)
        self.workbench.show_capture_shortcut(self.shortcut, hint)

    def _save_shortcut(self, binding: str) -> None:
        try:
            binding, modifiers, key = _native_hotkey(binding)
        except (TypeError, ValueError):
            self.workbench._status(tr("请使用 Ctrl 或 Alt，搭配字母、数字或 F1–F11。"), error=True)
            return
        if self.user32 is None:
            self.workbench._status(tr("截图快捷键不可用"), error=True)
            return
        previous = self.hotkey_id
        if previous is not None and binding == self.shortcut:
            self.workbench._status(tr("截图快捷键已保存。"))
            return
        identifier = 2 if previous == 1 else 1
        if not self.user32.RegisterHotKey(self.handle, identifier, modifiers, key):
            self.workbench._status(tr("此快捷键不可用，请换一个组合。"), error=True)
            self._sync_shortcut()
            return
        try:
            self.session.store.set_setting(CAPTURE_SHORTCUT, binding)
        except SQLiteError:
            self.user32.UnregisterHotKey(self.handle, identifier)
            self.workbench._status(tr("无法保存截图快捷键。"), error=True)
            self._sync_shortcut()
            return
        self.hotkey_id, self.shortcut = identifier, binding
        if previous is not None:
            self.user32.UnregisterHotKey(self.handle, previous)
        self._sync_shortcut()
        self.workbench._status(tr("截图快捷键已保存。"))

    def _restore(self) -> None:
        self._undock_pages()
        self.hide()
        self.workbench.showNormal()
        self.workbench.raise_()
        self.workbench.activateWindow()

    def _switch_view(self, selection: int) -> None:
        if selection == 0:
            self.views.setCurrentIndex(0)
            self._fit_details()
            return
        if not self.pages_docked:
            self.workbench.showMinimized()
            self.dock_layout.addWidget(self.workbench.pages, 1)
            self.dock_layout.addWidget(self.workbench.page_footer)
            self.pages_docked = True
        self.workbench._show_page(selection - 1)
        self.views.setCurrentIndex(1)
        self._fit_details()
        self.show()
        self._sync_delegation_notice()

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
        self._sync_delegation_notice()
        self.indicator.dock_on(self.source.currentData() or QApplication.primaryScreen(), self.indicator_position)
        self.indicator.show()

    def _remember_indicator_position(self, point: QPoint) -> None:
        self.indicator_position = point
        try:
            self.session.store.set_setting(INDICATOR_POSITION, [point.x(), point.y()])
        except SQLiteError:
            self._set_status(tr("无法保存浮窗位置。"))

    def _update_indicator(self) -> None:
        automatic = bool(self.mode.currentIndex())
        self.manual_shortcut_hint.setVisible(not automatic)
        if self.workbench.vision_mode:
            self.workbench.manual_shortcut_hint.setVisible(not automatic)
        self.start.setText(tr("暂停自动识别") if self.auto else
                           tr("开始自动识别") if automatic else tr("2 秒后截图"))
        self.start.setEnabled(self.source.count() > 0 and (self.auto or self.pending is None))
        if self.idle_warning:
            state = "长时间无操作", "#f87871"
        elif self.pending is not None and self.request == (self.generation, self._goal()):
            state = "正在分析", "#92c9c3"
        elif self.problem:
            state = "识别异常", "#84908b"
        elif self.auto and self.isVisible():
            state = "暂停取样", "#84908b"
        elif self.outside_allowlist:
            state = "白名单外", "#84908b"
        elif self.last_label is not None and self.last_goal == self._goal():
            state = LAMP_STATES[self.last_label]
        elif self._needs_key():
            state = "缺少 API key", "#84908b"
        elif self.config is None:
            model = self.workbench.codex_model
            message = "模型未配置"
            if model.id and model.supports_images is False:
                message = "仅支持文本"
            elif model.supports_images and not model.vision_allowed:
                message = "截图未授权"
            state = message, "#84908b"
        elif self.auto:
            state = "等待判断", "#84908b"
        elif automatic:
            state = "已暂停", "#84908b"
        else:
            state = "手动待命", "#84908b"
        message = tr(state[0])
        if state[0] == "正在分析" and self.analysis_seconds >= 3:
            message = tr("正在分析 · {0}秒", self.analysis_seconds)
        self.indicator.present(message, state[1],
                               warning=state[0] in {"模型未配置", "缺少 API key", "仅支持文本", "截图未授权", "长时间无操作", "可能分神"})

    def _refresh_displays(self, *_args) -> None:
        selected = self.source.currentData()
        screens = QApplication.screens()
        with QSignalBlocker(self.source):
            self.source.clear()
            for number, screen in enumerate(screens, start=1):
                self.source.addItem(tr("显示器 {0} · {1}", number, screen.name()).rstrip(" ·"), screen)
            if selected in screens:
                self.source.setCurrentIndex(screens.index(selected))
        if selected not in screens:
            self._reset()

    def _reset(self, *_args, preserve_auto: bool = False) -> None:
        self.auto = self.auto and preserve_auto
        if self.auto:
            self.timer.start()
        else:
            self.timer.stop()
        self.delay.stop()
        self.manual_delay.stop()
        self.cancel_request.set()
        self.generation += 1
        self.gate = ChangeGate()
        self.recent = RecentViews()
        self.outside_allowlist = False
        self._clear_result()
        self._model_status()
        if self.indicator.isVisible():
            self._show_indicator()
        else:
            self._update_indicator()

    def _clear_result(self, *, keep_foreground: bool = False) -> None:
        if not keep_foreground:
            self.foreground = ForegroundGate()
        self.local_context = None
        self._clear_idle()
        self.alert = False
        self.problem = False
        self.retry.hide()
        self.last_label = None
        self.workbench.set_visual_assessment(None)
        self.image = QImage()
        self.prompt = ""
        self._set_status("")
        self.preview.setText(tr("截图后将在这里显示所选屏幕。"))
        set_activity_text(self.summary, tr("等待分析"))
        self.summary.setVisible(self.config is not None and not self._needs_key())
        self.save_image.setEnabled(False)
        self.copy_prompt.setEnabled(False)
        if self.isVisible() and self._expanded_height is not None:
            self._fit_details()

    def _mode_changed(self, *_args) -> None:
        if self.workbench.vision_mode:
            buttons = self.workbench.vision_mode_buttons
            with QSignalBlocker(buttons):
                buttons.button(self.mode.currentIndex()).setChecked(True)
        self._reset()

    def _needs_key(self) -> bool:
        return getattr(self.config, "requires_key", False) and not self.config.api_key

    def _model_status(self) -> None:
        model = self.workbench.codex_model
        needs_key = self._needs_key()
        if needs_key:
            warning = tr("请在设置中为此模型服务重新输入 API key。")
        elif model.id and model.supports_images is False:
            warning = tr("所选 Codex 模型仅支持文本")
        elif model.supports_images and not model.vision_allowed:
            warning = tr("尚未允许向 Codex 发送截图")
        else:
            warning = tr("视觉模型未配置")
        self.model_warning.setText(warning)
        self.model_warning.setVisible(self.config is None or needs_key)
        self._set_status("")

    def _open_model_settings(self) -> None:
        if not self.workbench.vision_mode:
            self._configure()
            return
        self.navigation.setCurrentIndex(SETTINGS + 1)
        self.workbench.show_model_settings()

    def _sync_codex_model(self, prefer_codex: bool = False) -> None:
        if "vision" in self.workbench.model_services:
            return
        model = self.workbench.codex_model
        compatible = self.config is not None and not isinstance(self.config, CodexVision)
        use_codex = model.supports_images and model.vision_allowed
        if compatible and not (prefer_codex and use_codex):
            return
        config, error = None, None
        if use_codex:
            try:
                config = CodexVision(find_codex_executable(), model.id)
            except NlpError as exc:
                if compatible:
                    self.workbench._status(str(exc), error=True)
                    return
                error = str(exc)
        self._set_vision_config(config)
        if error:
            self.model_warning.setText(error)

    def _set_vision_config(self, config) -> None:
        if config != self.config:
            self.config = config
            self._reset(preserve_auto=True)
        elif config is None:
            self._model_status()
            self._update_indicator()

    def _use_compatible_model(self, config) -> None:
        self._set_vision_config(config)
        if config is None:
            self._sync_codex_model()

    def _configure(self) -> None:
        self.workbench._open_model_service("vision")

    def _enter_focus(self) -> None:
        self.workbench.showMinimized()
        self.hide()
        self._show_indicator()

    def start_focus(self) -> None:
        if self.mode.currentIndex() and not self._goal():
            self.workbench._edit_goal()
            self.workbench._status(tr("先填写主任务，再开始专注。"))
        elif self.auto or not self.mode.currentIndex():
            self._enter_focus()
        else:
            self._begin()

    def _begin(self) -> None:
        if self.auto:
            self._reset()
            self._set_status(tr("识别已暂停"))
            return
        if self.pending is not None or self.source.currentData() is None:
            return
        if self.mode.currentIndex() and not self._goal():
            self._set_status(tr("先在工作台填写主任务。"))
            return
        self.gate = ChangeGate()
        self.auto = bool(self.mode.currentIndex())
        self.problem = False
        self.alert = False
        if self.auto:
            self._enter_focus()
            self.delay.start(350)
        else:
            self._queue_manual_capture()

    def _queue_manual_capture(self) -> None:
        if self.pending is None and self.source.currentData() is not None:
            self._enter_focus()
            self.manual_delay.start(2000)

    def nativeEvent(self, event_type, message):
        if event_type == b"windows_generic_MSG":
            from ctypes.wintypes import MSG

            event = MSG.from_address(int(message))
            if event.message == 0x0312 and event.wParam == self.hotkey_id:
                self._queue_manual_capture()
                return True, 0
        return super().nativeEvent(event_type, message)

    def _start_capture(self) -> None:
        if self.auto:
            self.timer.start()
            self._sample()
        else:
            self._capture_once()

    def _capture_once(self) -> None:
        self.navigation.setCurrentIndex(0)
        image = self._grab_if_allowed()
        if image is None:
            self.open_panel()
        else:
            self._prepare(image, manual=True)

    def _grab(self) -> QImage:
        screen = self.source.currentData()
        return screen.grabWindow(0).toImage() if screen in QApplication.screens() else QImage()

    def _set_allowed_apps(self, apps: list[str]) -> None:
        self.allowed_apps = set(apps)
        self.outside_allowlist = False
        self.cancel_request.set()
        self.generation += 1
        self.gate = ChangeGate()
        self.recent = RecentViews()
        self._clear_result()
        self._model_status()
        self._update_indicator()

    @staticmethod
    def _excluded(observed: CaptureResult) -> bool:
        return observed.status == "excluded" or (
            observed.snapshot is not None and is_private_snapshot(observed.snapshot)
        )

    @staticmethod
    def _context(observed: CaptureResult) -> tuple[str, str]:
        snapshot = observed.snapshot
        if not snapshot:
            return ("", "")
        return vision_app_key(snapshot.app_name), snapshot.window_title.lstrip("●•* ").casefold()

    def _block_capture(self, message: str) -> None:
        self._discard_automatic_request()
        self.recent = RecentViews()
        self.gate = ChangeGate()
        self._clear_result()
        self._set_status(message)
        self._update_indicator()

    def _grab_if_allowed(self, before: CaptureResult | None = None) -> QImage | None:
        before = before or self._observe_front()
        if self._excluded(before):
            self._block_capture(tr("已跳过隐私窗口或密码管理器。"))
            return None
        app = vision_app_key(self._foreground_app()) if self.allowed_apps else ""
        self.outside_allowlist = bool(self.allowed_apps and app not in self.allowed_apps)
        if self.outside_allowlist:
            self._block_capture(tr("前台应用不在识别白名单中。本次未截图。"))
            return None
        image = self._grab()
        # Two tabs in the same allowed browser can have different privacy states.
        after = self._observe_front()
        if self._excluded(after):
            self._block_capture(tr("已跳过隐私窗口或密码管理器。"))
            return None
        if ((self.allowed_apps and vision_app_key(self._foreground_app()) != app)
                or (before.snapshot and (not after.snapshot or before.snapshot.key != after.snapshot.key))):
            self._block_capture(tr("前台窗口正在切换。"))
            return None
        return image

    def _indicator_pixels(self, image: QImage) -> QRect:
        screen = self.source.currentData()
        if not self.indicator.isVisible() or screen is None:
            return QRect()
        bounds = screen.geometry()
        area = self.indicator.frameGeometry().intersected(bounds)
        if area.isEmpty():
            return QRect()
        area.translate(-bounds.topLeft())
        sx, sy = image.width() / bounds.width(), image.height() / bounds.height()
        return QRect(round(area.x() * sx), round(area.y() * sy),
                     round(area.width() * sx), round(area.height() * sy))

    def _sample(self) -> None:
        self._sync_goal()
        if not self.workbench.isMinimized() or self.isVisible() or self.manual_delay.isActive():
            self.gate.pause()
            self.foreground.pause()
            self.idle_watch = IdleWatch()
            if not self.workbench.isMinimized() or self.manual_delay.isActive():
                self._clear_idle()
            return
        observed = self._observe_front()
        snapshot = observed.snapshot
        app = snapshot.app_name if snapshot else (self._foreground_app() if self.allowed_apps else "")
        outside_allowlist = bool(self.allowed_apps and vision_app_key(app) not in self.allowed_apps)
        if outside_allowlist != self.outside_allowlist:
            self.outside_allowlist = outside_allowlist
            self._update_indicator()
        if outside_allowlist or self._excluded(observed):
            self._discard_automatic_request()
            self.gate = ChangeGate()
            self.recent = RecentViews()
            if (self.foreground.candidate is not None or self.foreground.accepted is not None
                    or self.last_label is not None or not self.image.isNull()):
                self._clear_result()
                self._update_indicator()
            return
        context = self._context(observed)
        now = monotonic()
        self.recent.expire(now)
        previous = self.foreground.candidate or self.foreground.accepted
        if previous is not None and previous != context:
            if self.request_context != context:
                self._discard_automatic_request()
            self.gate.pause()
            # A local title match may never replace the last captured image.
            # Invalidate the whole previous result before timing the new window.
            self._clear_result()
            self._update_indicator()
        ready = self.foreground.ready(context, now)
        idle_image = self._check_idle(context, now)
        if self.foreground.candidate != context:
            # A privacy or foreground change invalidated the idle sample.
            return
        if ready and snapshot and self.session.goal:
            result = classify_matching_foreground(snapshot, self.session.goal)
            if result is not None:
                self.foreground.accept()
                self.local_context = context
                self._apply_assessment(VisualAssessment(result.label, snapshot.window_title[:140],
                                                        result.reason, "foreground"))
                return
        if context == self.local_context or self.config is None or self._needs_key():
            return
        waiting = self.pending is not None or now - self.last_model_started < AUTO_REQUEST_INTERVAL
        if waiting and not (ready and self.recent):
            return
        if not ready and context != self.foreground.accepted:
            return
        image = idle_image if idle_image is not None else self._grab_if_allowed(observed)
        if image is None:
            self.gate.pause()
            return
        if image.isNull():
            self._capture_failed()
            return
        frame = fingerprint(image)
        if max(frame) < 9:
            self.gate.pause()
        elif ready or self.gate.update(frame, now):
            key = view_key(context, image, self._indicator_pixels(image))
            cached = self.recent.get(key)
            if waiting and cached is None:
                return
            self.foreground.accept()
            self.gate.accept(frame, now)
            if cached is not None:
                self._display_image(image, self._goal())
                self._apply_assessment(cached)
            else:
                self._prepare(image, automatic_context=context)
                self.request_key = key

    def _discard_automatic_request(self) -> None:
        if (self.pending is not None and self.request_context is not None
                and self.request == (self.generation, self._goal())):
            self.cancel_request.set()
            self.generation += 1
            self.summary.hide()
            self._update_indicator()

    def _set_alert_settings(self, minutes: int, sound: bool) -> None:
        if minutes != self.idle_minutes:
            self.idle_minutes = minutes
            self._clear_idle()
        self.sound_enabled = sound

    def _clear_idle(self) -> None:
        self.idle_watch = IdleWatch()
        if self.idle_warning:
            self.idle_warning = False
            self.idle_notice.hide()
            self._update_indicator()

    def _check_idle(self, context: tuple[str, str], now: float) -> QImage | None:
        idle = self._idle_seconds() if self.auto and self.idle_minutes else None
        if idle is None or idle < 4 or not context[0]:
            self._clear_idle()
            return None
        if self.idle_watch.context == context and now - self.idle_watch.last_sample < 3:
            return None
        image = self._grab_if_allowed()
        if image is None or image.isNull():
            self._clear_idle()
            return None
        frame = fingerprint(image)
        if max(frame) < 9:
            self._clear_idle()
            return image
        warning = self.idle_watch.update(context, frame, now, idle, self.idle_minutes * 60)
        if warning != self.idle_warning:
            self.idle_warning = warning
            self.idle_notice.setVisible(warning)
            self._update_indicator()
            if warning:
                self._attention()
        return image

    def _attention(self) -> None:
        if not self.indicator.isVisible():
            return
        self.indicator.attention()
        now = monotonic()
        if self.sound_enabled and now - self.last_sound >= 30:
            QApplication.beep()
            self.last_sound = now

    def _goal(self) -> tuple[str, ...]:
        goal = self.session.goal
        return (goal.id, goal.title, goal.next_step) if goal else ()

    def _sync_goal(self) -> tuple[str, ...]:
        goal = self._goal()
        if goal != self.last_goal:
            self.last_goal = goal
            self.cancel_request.set()
            self.generation += 1
            self.gate = ChangeGate()
            self.recent = RecentViews()
            self._clear_result()
            self._model_status()
            self._update_indicator()
        # A personal bookmark belongs in the panel, outside the screenshot request.
        title, step = goal[1:] if goal else ("", "")
        context = tr("主任务：{0}\n下一步：{1}", title or tr("未填写"), step or tr("未填写"))
        if self.session.progress and self.session.progress.note:
            context += "\n" + tr("已确认进度：{0}", self.session.progress.note)
        self.goal_context.setText(context)
        return goal

    def _fit_details(self) -> None:
        # A title-only match has no screenshot to inspect, save or copy.
        compact = (not self.views.currentIndex() and self.local_context is not None
                   and self.image.isNull())
        for widget in (self.preview, self.save_image, self.copy_prompt):
            widget.setVisible(not compact)
        if compact:
            if self._expanded_height is None:
                self._expanded_height = self.height()
            self.ensurePolished()
            layout = self.layout()
            layout.activate()
            margins = layout.contentsMargins()
            content = self.analysis_layout.heightForWidth(self.width() - margins.left() - margins.right())
            header = layout.itemAt(0).sizeHint().height()
            height = margins.top() + header + 3 * layout.spacing() + content + margins.bottom()
            self.resize(self.width(), min(self._expanded_height, height))
        elif self._expanded_height is not None:
            self.resize(self.width(), self._expanded_height)
            self._expanded_height = None
            if self.isVisible() and self.screen():
                area = self.screen().availableGeometry()
                if self.frameGeometry().bottom() > area.bottom():
                    self.move(self.x(), max(area.top(), area.bottom() + 1 - self.frameGeometry().height()))

    def _fit_preview(self) -> None:
        size = self.preview.contentsRect().size()
        if not size.isEmpty():
            self.preview.setPixmap(QPixmap.fromImage(self.image).scaled(
                size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation,
            ))

    def _set_status(self, message: str) -> None:
        self.status.setText(message)
        self.status.setVisible(bool(message))

    def _capture_failed(self) -> None:
        self._reset()
        self.problem = True
        set_activity_text(self.summary, tr("截图失败，请确认显示器已连接。"))
        self.summary.show()
        self._update_indicator()

    def _display_image(self, image: QImage, goal: tuple[str, ...]) -> None:
        self.retry.hide()
        self.image = image
        if self.isVisible() and self._expanded_height is not None:
            self._fit_details()
        self.prompt = analysis_prompt(*goal[1:] if goal else ("", ""))
        self._fit_preview()
        self.save_image.setEnabled(True)
        self.copy_prompt.setEnabled(True)

    def _prepare(self, image: QImage, *, manual: bool = False,
                 automatic_context: tuple[str, str] | None = None) -> None:
        goal = self._sync_goal()
        if image.isNull():
            self._capture_failed()
            if manual:
                self.open_panel()
            return
        self._display_image(image, goal)
        if self.config and not self._needs_key() and goal and self.pending is None:
            self.alert = False
            self.problem = False
            self.workbench.set_visual_assessment(None)
            self.request = (self.generation, goal)
            self.request_context = automatic_context
            self.request_key = None
            self.cancel_request = Event()
            payload = automatic_model_image(image) if automatic_context is not None else image
            prompt = model_analysis_prompt(*goal[1:])
            self.analysis_started = monotonic()
            self.analysis_seconds = 0
            if automatic_context is not None:
                self.last_model_started = self.analysis_started
            if isinstance(self.config, CodexVision):
                self.pending = self.executor.submit(self.config.assess, payload, prompt, self.cancel_request)
            else:
                client = OpenAICompatibleClient(self.config)
                self.pending = self.executor.submit(assess_image, payload, prompt, client)
            self.results.start()
            set_activity_text(self.summary, tr("正在分析"))
            self.summary.show()
            self._model_status()
            self._update_indicator()
        elif self.pending is None:
            self.summary.hide()
            self._set_status(tr("先在工作台填写主任务。") if self.config and not goal else "")
            self._update_indicator()
        if manual:
            self.open_panel()

    def _retry_analysis(self) -> None:
        goal = self._sync_goal()
        if (not self.problem or self.image.isNull() or self.pending is not None
                or self.request != (self.generation, goal)):
            return
        # Resubmit only the image shown in the panel, never the live desktop.
        key = self.request_key
        self._prepare(self.image, automatic_context=self.request_context)
        self.request_key = key

    def _request_still_current(self) -> bool:
        if self.request_context is None or self.isVisible() or not self.workbench.isMinimized():
            # Manual captures and paused panels refer to the displayed image.
            return True
        observed = self._observe_front()
        if self._excluded(observed):
            self._block_capture(tr("已跳过隐私窗口或密码管理器。"))
            return False
        if self._context(observed) != self.request_context:
            self._clear_result()
            return False
        # A PDF or browser can replace a whole page without changing the title.
        # Validate locally before caching or sounding an alert.
        if self.gate.baseline is None:
            return True
        current = self._grab_if_allowed(observed)
        if current is None:
            return False
        if current.isNull():
            self._capture_failed()
            return False
        if self.gate.reject_if_changed(fingerprint(current)):
            self._clear_result(keep_foreground=True)
            return False
        return True

    def _poll_result(self) -> None:
        if self.pending is None:
            return
        if not self.pending.done():
            elapsed = int(monotonic() - self.analysis_started)
            if elapsed >= 3 and elapsed != self.analysis_seconds and self.request == (self.generation, self._goal()):
                self.analysis_seconds = elapsed
                set_activity_text(self.summary, tr("正在分析 · {0}秒", elapsed))
                self._update_indicator()
            return
        pending, self.pending = self.pending, None
        self.results.stop()
        if self.request != (self.generation, self._goal()):
            self._sync_goal()
        elif self._request_still_current():
            self.summary.show()
            try:
                result = pending.result()
            except (NlpError, ValueError, OSError) as error:
                self.problem = True
                self.last_label = None
                self.retry.show()
                set_activity_text(self.summary, tr("视觉分析暂不可用"))
                self._set_status(str(error) if isinstance(error, NlpError)
                                 else tr("检查模型地址、密钥及模型是否支持图像。"))
            else:
                if self.request_key is not None:
                    self.recent.remember(self.request_key, result, monotonic())
                self._apply_assessment(result)
        self._update_indicator()

    def _apply_assessment(self, result: VisualAssessment) -> None:
        self.alert = (result.label == ActivityLabel.OPTIONAL_EXPLORATION
                      and self.last_label != result.label and not self.isVisible())
        self.last_label = result.label
        self.workbench.set_visual_assessment(result)
        self.problem = False
        self.retry.hide()
        evidence = tr("标题线索：{0}", result.evidence) if result.source == "foreground" else tr("可见依据：{0}", result.evidence)
        set_activity_text(self.summary, f"{tr(CLASSIFICATIONS[result.label])}\n{result.activity}\n{evidence}", result.label)
        self.summary.show()
        self._model_status()
        self._update_indicator()
        if self.alert:
            self._attention()

    def _copy(self) -> None:
        QApplication.clipboard().setText(self.prompt)
        self._set_status(tr("分析指令已复制。"))

    def _save(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr("保存截图"), "intentaware-vision.png", "PNG (*.png)")
        if path and not self.image.save(path, "PNG"):
            self._set_status(tr("无法保存截图，请换一个可写目录。"))

    def shutdown(self) -> None:
        if self.exiting:
            return
        self.exiting = True
        self._undock_pages()
        self._reset()
        self.results.stop()
        self.executor.shutdown(wait=False, cancel_futures=True)
        if self.hotkey_id is not None:
            self.user32.UnregisterHotKey(self.handle, self.hotkey_id)
            self.hotkey_id = None
        self.indicator.close()
        self.close()

    def closeEvent(self, event) -> None:
        self._undock_pages()
        super().closeEvent(event)
        self._update_indicator()
