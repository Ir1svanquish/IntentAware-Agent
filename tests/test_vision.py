"""Bounded visual triggering for the local display preview."""

import json
from concurrent.futures import Future

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

from intentaware.activity.vision import (
    ChangeGate, VisualAssessment, assess_image, changed_area, fingerprint, vision_config,
)
from intentaware.contracts import ActivityLabel
from intentaware.memory.store import SQLiteStore
from intentaware.nlp.llm import OpenAICompatibleClient
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow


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


def test_minimize_reuse_workbench_pages_and_notify_once(tmp_path):
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "focus.sqlite3"))
    session.set_goal("Write report", "Explain F1")
    workbench = MainWindow(session)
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

        focus.indicator.button.click()
        assert focus.isVisible() and workbench.isMinimized()
        assert "Video" in focus.summary.text()
        focus.navigation.setCurrentIndex(1)
        assert focus.pages_docked and workbench.pages is original_pages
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
