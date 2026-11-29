"""Bounded visual triggering for the local display preview."""

import json
from concurrent.futures import Future
from threading import Event

from PySide6.QtCore import QAbstractAnimation, QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QImage, QMouseEvent, QPainter
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from intentaware.activity.vision import (
    ChangeGate, VisualAssessment, assess_image, changed_area, fingerprint, vision_config,
)
from intentaware.contracts import ActivityLabel
from intentaware.memory.store import SQLiteStore
from intentaware.nlp.llm import OpenAICompatibleClient
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import DELEGATION, WORKBENCH, MainWindow


def screen(left: str, right: str, caret: bool = False) -> bytes:
    image = QImage(960, 540, QImage.Format.Format_RGB32)
    image.fill(QColor(left))
    with QPainter(image) as painter:
        painter.fillRect(480, 0, 480, 540, QColor(right))
        if caret:
            painter.fillRect(60, 50, 5, 25, QColor("#d45555"))
    return fingerprint(image)


def test_small_change_does_not_trigger_and_stable_large_change_triggers_once():
    gate = ChangeGate()
    baseline = screen("#dadada", "#202024")
    caret = screen("#dadada", "#202024", caret=True)
    changed = screen("#dadada", "#267bb7")
    assert changed_area(baseline, caret) < 0.01
    assert changed_area(baseline, changed) >= 0.49
    assert not gate.update(baseline, 0)
    assert not gate.update(caret, 1)
    assert not gate.update(changed, 2)
    assert not gate.update(changed, 3)
    assert gate.update(changed, 4)
    assert not gate.update(changed, 20)


def test_changing_frames_require_stability_and_respect_cooldown():
    gate = ChangeGate()
    baseline = screen("#ffffff", "#ffffff")
    changed = screen("#ffffff", "#285384")
    moving = screen("#ffffff", "#123c36")
    gate.accept(baseline, 0)
    assert not gate.update(changed, 1)
    assert not gate.update(moving, 2)
    assert not gate.update(changed, 3)
    assert not gate.update(changed, 5)
    assert gate.update(changed, 15)
    assert not gate.update(moving, 16)
    gate.pause()
    assert not gate.update(moving, 30)
    assert gate.update(moving, 32)


def test_model_receives_image_and_validates_the_result():
    seen = {}

    def transport(url, payload, headers, timeout):
        seen.update(payload)
        result = {"label": "optional_exploration", "activity": "Watching a video", "evidence": "Video player"}
        return json.dumps({"choices": [{"message": {"content": json.dumps(result)}}]}).encode()

    image = QImage(128, 72, QImage.Format.Format_RGB32)
    image.fill(QColor("#345678"))
    config = vision_config("http://127.0.0.1:11434/v1", "vision-test", "")
    assessment = assess_image(image, "Main task: Write a report", OpenAICompatibleClient(config, transport=transport))
    assert assessment.label == ActivityLabel.OPTIONAL_EXPLORATION
    content = seen["messages"][1]["content"]
    assert content[0]["text"] == "Main task: Write a report"
    assert content[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")


def test_codex_classifies_through_an_ephemeral_read_only_request(monkeypatch, tmp_path):
    from pathlib import Path
    from intentaware import codex_cli
    from intentaware.activity import vision_codex

    seen = {}

    class CodexProcess:
        returncode = 0

        def __init__(self, command, **kwargs):
            seen.update(command=command, folder=Path(kwargs["cwd"]))

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def communicate(self, prompt=None, **_kwargs):
            seen["prompt"] = prompt
            command = seen["command"]
            assert Path(command[command.index("--image") + 1]).is_file()
            output = Path(command[command.index("--output-last-message") + 1])
            output.write_text(json.dumps({"label": "unclear", "activity": "Loading", "evidence": "Blank window"}))

    monkeypatch.setattr(codex_cli.subprocess, "Popen", CodexProcess)
    executable = tmp_path / "codex.exe"
    executable.touch()
    backend = vision_codex.codex_vision_config(str(executable), "gpt-6.2-sol")
    frame = QImage(128, 72, QImage.Format.Format_RGB32)
    frame.fill(QColor("white"))
    result = backend.assess(frame, "Explain 宏平均 F1", Event())
    assert result.label == ActivityLabel.UNCLEAR
    assert "Explain 宏平均 F1" in seen["prompt"]
    assert "--ephemeral" in seen["command"] and "read-only" in seen["command"]
    assert "shell_tool" in seen["command"] and not seen["folder"].exists()


def test_minimize_reuse_workbench_pages_and_notify_once(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write report", "Explain F1")
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    original_pages = workbench.pages
    try:
        workbench.show()
        workbench.showMinimized()
        app.processEvents()
        assert focus.indicator.isVisible()
        assert focus.indicator.windowFlags() & Qt.WindowType.WindowStaysOnTopHint
        assert focus.indicator.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        focus.auto = True
        for expected in (True, False):
            future = Future()
            future.set_result(VisualAssessment(ActivityLabel.OPTIONAL_EXPLORATION, "Video", "A player"))
            focus.pending = future
            focus.request = (focus.generation, focus._goal())
            focus._poll_result()
            assert focus.alert is expected

        QTest.mouseClick(focus.indicator, Qt.MouseButton.LeftButton, pos=QPoint(100, 35))
        assert focus.isVisible() and workbench.isMinimized()
        assert "Video" in focus.summary.text()
        focus.navigation.setCurrentIndex(1)
        assert focus.pages_docked and workbench.pages is original_pages
        assert workbench.activity_label.text() == "Video"
        assert "A player" in workbench.classification_label.text()
        workbench.correction_button.click()
        workbench.progress_input.setText("F1 table completed")
        workbench.save_goal_button.click()
        assert session.progress.note == "F1 table completed"
        focus.navigation.setCurrentIndex(2)
        assert workbench.pages.currentIndex() == 1
        focus.navigation.setCurrentIndex(3)
        assert workbench.pages.currentIndex() == 2
        focus._restore()
        assert workbench.page_layout.indexOf(original_pages) == 1
        assert not focus.indicator.isVisible()
    finally:
        focus.shutdown()
        workbench.close()


def test_focus_shortcuts_open_the_existing_editors_and_keep_unsaved_input(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write report", "Explain F1")
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    indicator = focus.indicator
    try:
        workbench.show()
        workbench.showMinimized()
        app.processEvents()
        assert indicator.breath.state() == QAbstractAnimation.State.Running
        indicator.breath.setCurrentTime(indicator.breath.duration() // 2)
        assert indicator.lamp.breath == 1.0

        QTest.mouseClick(indicator.correction_button, Qt.MouseButton.LeftButton)
        assert focus.pages_docked and workbench.pages.currentIndex() == WORKBENCH
        assert workbench.correction_editor.isVisible()
        workbench.goal_input.setText("Draft revision")

        QTest.mouseClick(indicator.delegation_button, Qt.MouseButton.LeftButton)
        assert workbench.pages.currentIndex() == DELEGATION
        assert workbench.question_input.isVisible()
        assert session.jobs == []
        workbench.question_input.setText("Find a reference")

        QTest.mouseClick(indicator, Qt.MouseButton.LeftButton, pos=QPoint(100, 35))
        assert focus.views.currentIndex() == 0
        QTest.mouseClick(indicator.correction_button, Qt.MouseButton.LeftButton)
        assert workbench.goal_input.text() == "Draft revision"
        QTest.mouseClick(indicator.delegation_button, Qt.MouseButton.LeftButton)
        assert workbench.question_input.text() == "Find a reference"
        assert session.goal.title == "Write report" and session.jobs == []

        focus._restore()
        assert indicator.breath.state() == QAbstractAnimation.State.Stopped
    finally:
        focus.shutdown()
        workbench.close()


def test_open_details_keeps_automatic_start_and_shows_current_task(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Draft the evaluation", "Compare F1 scores")
    workbench = MainWindow(session)
    focus = VisionPreview(session, workbench)
    try:
        workbench.show()
        focus.mode.setCurrentIndex(1)
        focus.start.click()
        app.processEvents()
        QTest.mouseClick(focus.indicator, Qt.MouseButton.LeftButton, pos=QPoint(100, 35))
        assert focus.delay.isActive() or focus.timer.isActive()
        assert "Draft the evaluation" in focus.goal_context.text()
        assert "Compare F1 scores" in focus.goal_context.text()
        focus.start.click()
        assert not focus.auto and not focus.delay.isActive() and not focus.timer.isActive()
    finally:
        focus.shutdown()
        workbench.close()


def test_workbench_starts_focus_and_synchronizes_recognition_mode(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    try:
        workbench.show()
        assert workbench.vision_mode_buttons.checkedId() == focus.mode.currentIndex() == 1
        assert workbench.menuWidget() is None
        workbench.start_focus_button.click()
        assert workbench.correction_editor.isVisible()
        assert not workbench.isMinimized()
        session.set_goal("Write report", "Explain F1")
        workbench.start_focus_button.click()
        app.processEvents()
        assert workbench.isMinimized() and focus.indicator.isVisible()
        assert focus.auto and focus.delay.isActive()
        focus._restore()
        workbench.start_focus_button.click()
        assert focus.auto and workbench.isMinimized()
        focus._restore()
        workbench.vision_mode_buttons.button(0).click()
        assert focus.mode.currentIndex() == 0 and not focus.auto
        workbench.start_focus_button.click()
        assert workbench.isMinimized() and not focus.delay.isActive()
        assert not focus.manual_delay.isActive()
        QTest.mouseClick(focus.indicator, Qt.MouseButton.LeftButton, pos=QPoint(100, 35))
        focus.mode.setCurrentIndex(1)
        assert workbench.vision_mode_buttons.checkedId() == 1
    finally:
        focus.shutdown()
        workbench.close()


def test_appearance_setting_updates_workbench_and_focus_details(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    try:
        before = (workbench.styleSheet(), focus.styleSheet())
        workbench.appearance_combo.setCurrentIndex(workbench.appearance_combo.findData("dark"))
        assert workbench.appearance == "dark"
        assert session.store.get_setting("appearance") == "dark"
        assert workbench.styleSheet() != before[0] and focus.styleSheet() != before[1]
        workbench.appearance_combo.setCurrentIndex(workbench.appearance_combo.findData("light"))
        assert (workbench.styleSheet(), focus.styleSheet()) == before
    finally:
        focus.shutdown()
        workbench.close()


def test_shortcut_conflict_keeps_active_manual_shortcut_and_model_warning(tmp_path, monkeypatch):
    from intentaware.localization import tr

    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    registrations = {}

    class Hotkeys:
        def RegisterHotKey(self, _handle, identifier, modifiers, key):
            if key == 0x79:
                return False
            registrations[identifier] = (modifiers, key)
            return True

        def UnregisterHotKey(self, _handle, identifier):
            registrations.pop(identifier)

    try:
        workbench.show()
        monkeypatch.setattr(focus, "user32", Hotkeys())
        focus._save_shortcut("Ctrl+Shift+F9")
        assert session.store.get_setting("capture_shortcut") == "Ctrl+Shift+F9"
        focus._save_shortcut("Ctrl+Shift+F10")
        assert session.store.get_setting("capture_shortcut") == "Ctrl+Shift+F9"
        assert list(registrations.values()) == [(0x4006, 0x78)]
        assert workbench.manual_shortcut_hint.isHidden()
        workbench.vision_mode_buttons.button(0).click()
        assert "Ctrl+Shift+F9" in workbench.manual_shortcut_hint.text()
        assert "Ctrl+Shift+F9" in focus.manual_shortcut_hint.text()
        focus.open_panel()
        assert focus.model_warning.isVisible()
        assert focus.model_warning.text() == tr("视觉模型未配置")
        assert not focus.summary.isVisible()
    finally:
        focus.shutdown()
        workbench.close()


def test_visual_result_is_invalidated_after_task_correction(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write report", "Explain F1")
    workbench = MainWindow(session)
    focus = VisionPreview(session, workbench)
    try:
        workbench.show()
        workbench.showMinimized()
        app.processEvents()
        focus.image = QImage(128, 72, QImage.Format.Format_RGB32)
        focus.last_goal = focus._goal()
        focus.summary.setText("Old task result")
        focus.copy_prompt.setEnabled(True)
        session.set_goal("Prepare slides", "Draw the architecture")
        QTest.mouseClick(focus.indicator, Qt.MouseButton.LeftButton, pos=QPoint(100, 35))
        assert "Prepare slides" in focus.goal_context.text()
        assert "Old task result" not in focus.summary.text()
        assert not focus.copy_prompt.isEnabled()
    finally:
        focus.shutdown()
        workbench.close()


def test_focus_lamp_drag_does_not_open_details_and_keeps_position(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    database = tmp_path / "focus.sqlite3"
    session = DesktopSession(SQLiteStore(database))
    workbench = MainWindow(session)
    focus = VisionPreview(session, workbench)
    try:
        workbench.show()
        workbench.showMinimized()
        app.processEvents()
        light = focus.indicator
        origin = light.pos()
        start = light.mapToGlobal(QPoint(26, 28))
        destination = start - QPoint(80, 70)
        left = Qt.MouseButton.LeftButton
        none = Qt.MouseButton.NoButton
        for kind, point, button, pressed in (
            (QEvent.Type.MouseButtonPress, start, left, left),
            (QEvent.Type.MouseMove, destination, none, left),
            (QEvent.Type.MouseButtonRelease, destination, left, none),
        ):
            event = QMouseEvent(kind, QPointF(light.mapFromGlobal(point)), QPointF(point),
                                button, pressed, Qt.KeyboardModifier.NoModifier)
            app.sendEvent(light, event)
        assert light.pos() == origin - QPoint(80, 70)
        assert not focus.isVisible()
        assert session.store.get_setting("focus_indicator_position") == [light.x(), light.y()]
        workbench.showNormal()
        workbench.showMinimized()
        app.processEvents()
        assert light.pos() == origin - QPoint(80, 70)
    finally:
        focus.shutdown()
        workbench.close()


def test_vision_allowlist_blocks_screen_capture_and_persists(tmp_path, monkeypatch):
    from intentaware.activity.models import CaptureResult

    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write report", "Explain F1")
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    captures = []
    frame = QImage(24, 16, QImage.Format.Format_RGB32)
    frame.fill(QColor("white"))
    try:
        workbench.vision_allowlist_input.setPlainText("Code.exe\nCODE\nfirefox")
        workbench.vision_save_allowlist.click()
        assert session.store.get_setting("vision_allowed_apps") == ["code", "firefox"]
        workbench.showMinimized()
        app.processEvents()
        focus.config = vision_config("http://127.0.0.1:11434/v1", "fixture", "")
        monkeypatch.setattr(focus, "_grab", lambda: captures.append(True) or frame)
        monkeypatch.setattr(focus, "_observe_front", lambda: CaptureResult(None, "unavailable"))
        monkeypatch.setattr(focus, "_prepare", lambda *args, **kwargs: None)
        monkeypatch.setattr(focus, "_foreground_app", lambda: "notepad.exe")
        focus._sample()
        assert not captures and focus.outside_allowlist
        focus._start_capture()
        assert not captures and focus.outside_allowlist
        focus.hide()
        monkeypatch.setattr(focus, "_foreground_app", lambda: "CODE.EXE")
        ticks = iter((10.0, 11.0))
        monkeypatch.setattr("intentaware.ui.vision_preview.monotonic", lambda: next(ticks))
        focus._sample()
        focus._sample()
        assert len(captures) == 1 and not focus.outside_allowlist
    finally:
        focus.shutdown()
        workbench.close()


def test_automatic_stable_foreground_routes_without_repeated_model_requests(tmp_path, monkeypatch):
    from intentaware.activity.models import ActivitySnapshot, CaptureResult
    from intentaware.activity.vision import automatic_model_image

    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write the model evaluation report", "Explain the macro-F1 table")
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    native = ActivitySnapshot("WINWORD.EXE", "Model Evaluation Report.docx - Word")
    calls = []
    frame = QImage(1920, 1080, QImage.Format.Format_RGB32)
    frame.fill(QColor("white"))
    try:
        focus.config = vision_config("http://127.0.0.1:11434/v1", "fixture", "")
        workbench.showMinimized()
        app.processEvents()
        monkeypatch.setattr(focus, "_observe_front", lambda: CaptureResult(native))
        monkeypatch.setattr(focus, "_grab", lambda: calls.append("capture") or frame)
        monkeypatch.setattr(focus, "_prepare", lambda *args, **kwargs: calls.append("model"))
        ticks = iter((0.0, 1.0, 2.0, 3.0, 4.0, 15.0, 30.0))
        monkeypatch.setattr("intentaware.ui.vision_preview.monotonic", lambda: next(ticks))
        for _ in range(3):
            focus._sample()
        assert focus.last_label == ActivityLabel.DIRECT_PROGRESS
        assert not calls
        native = ActivitySnapshot("firefox.exe", "Loading - Firefox")
        for _ in range(4):
            focus._sample()
        assert calls.count("model") == 1
        reduced = automatic_model_image(frame)
        assert (reduced.width(), reduced.height()) == (1280, 720)
    finally:
        focus.shutdown()
        workbench.close()


def test_still_screen_alerts_once_and_clears_with_motion_or_input(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    workbench = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, workbench)
    alerts = []
    idle = 5.0
    frame = QImage(120, 90, QImage.Format.Format_RGB32)
    frame.fill(QColor("white"))
    try:
        focus.auto = True
        focus.idle_minutes = 2
        monkeypatch.setattr(focus, "_idle_seconds", lambda: idle)
        monkeypatch.setattr(focus, "_grab", lambda: frame)
        monkeypatch.setattr(focus, "_attention", lambda: alerts.append(True))
        context = ("code", "workspace")
        focus._check_idle(context, 0)
        idle = 126.0
        focus._check_idle(context, 121)
        focus._check_idle(context, 125)
        assert focus.idle_warning and alerts == [True]
        assert focus.indicator.status.property("warning")
        frame.fill(QColor("#334699"))
        focus._check_idle(context, 130)
        assert not focus.idle_warning
        idle = 1.0
        focus._check_idle(context, 260)
        assert not focus.idle_warning and focus.idle_watch.frame is None
        assert alerts == [True]
    finally:
        focus.shutdown()
        workbench.close()
