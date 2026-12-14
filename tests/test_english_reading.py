"""Reading a named paper in English, with no access to a real desktop or model."""

import re

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from intentaware.activity.models import ActivitySnapshot, CaptureResult
from intentaware.activity.vision import VisualAssessment
from intentaware.contracts import ActivityContext, ActivityLabel, Goal
from intentaware.localization import get_language, set_language
from intentaware.memory.store import SQLiteStore
from intentaware.nlp.local import LocalActivityClassifier, LocalTaskRecognizer, classify_matching_foreground
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow


TITLE = "Read Attention Is All You Need"
STEP = "Explain the scaling in Section 3.2.1, then compare the heads in Section 3.2.2."
QUESTION = ("Why does the original Transformer divide dot products by the square root of the key "
            "dimension? Answer in two short sentences and cite the original paper.")


@pytest.fixture(autouse=True)
def english():
    previous = get_language()
    set_language("en")
    yield
    set_language(previous)


@pytest.mark.parametrize("app,title", [
    ("AcroRd32.exe", "Attention Is All You Need.pdf - Adobe Acrobat Reader"),
    ("chrome.exe", "[1706.03762] Attention Is All You Need - Google Chrome"),
    ("msedge.exe", "Attention Is All You Need - Microsoft Edge"),
    ("firefox.exe", "attention_is_all_you_need.pdf — Mozilla Firefox"),
])
def test_named_paper_matches_reading_task_even_when_next_step_is_specific(app, title):
    goal = Goal(TITLE, STEP)
    snapshot = ActivitySnapshot(app, title)
    match = classify_matching_foreground(snapshot, goal)
    assert match and match.label == ActivityLabel.DIRECT_PROGRESS
    assert not re.search("[一-龥]", match.reason)
    activity = LocalTaskRecognizer().infer(snapshot).activity
    assert LocalActivityClassifier().classify(ActivityContext(goal, activity)).label == match.label


@pytest.mark.parametrize("title", [
    "All You Need Is Love.pdf", "All You Need.pdf", "1706.03762.pdf",
    "arxiv.org/pdf/1706.03762#page=4", "Attention Is All You Need - YouTube - Google Chrome",
    "Attention Is All You Need - Google Search - Google Chrome",
    "Attention Is All You Need - Incognito", "Attention - Google Chrome", "Attention Is - Firefox",
])
def test_uncertain_or_private_titles_do_not_trigger_local_green(title):
    assert classify_matching_foreground(ActivitySnapshot("chrome.exe", title), Goal(TITLE, STEP)) is None


def test_paper_is_reference_material_for_a_writing_task():
    result = classify_matching_foreground(
        ActivitySnapshot("AcroRd32.exe", "Attention Is All You Need.pdf"),
        Goal("Write a report on Attention Is All You Need", "Draft the introduction"),
    )
    assert result and result.label == ActivityLabel.NECESSARY_PREPARATION


def test_paper_title_as_goal_with_reading_as_next_step():
    match = classify_matching_foreground(
        ActivitySnapshot("firefox.exe", "[1810.04805v2] BERT: Pre-training of Deep Bidirectional "
                         "Transformers for Language Understanding — Mozilla Firefox"),
        Goal("BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
             "Read the section on masked language modeling"),
    )
    assert match and match.label == ActivityLabel.DIRECT_PROGRESS


def test_return_to_named_paper_discards_prior_screen_without_another_capture(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication(["reading", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "switch.sqlite3"))
    session.set_goal(TITLE, STEP, "Page 4, Equation (1)")
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    try:
        current = ActivitySnapshot("chrome.exe", "1706.03762.pdf")
        monkeypatch.setattr(panel, "_observe_front", lambda: CaptureResult(current))
        monkeypatch.setattr(panel, "_grab", lambda: pytest.fail("unexpected screen capture"))
        window.showMinimized()
        app.processEvents()
        panel._set_alert_settings(0, False)
        ticks = iter([0.0, 1.0, 2.0, 3.0, 4.0])
        monkeypatch.setattr("intentaware.ui.vision_preview.monotonic", lambda: next(ticks))
        panel._sample()
        panel._sample()
        page = QImage(240, 320, QImage.Format.Format_RGB32)
        page.fill(Qt.GlobalColor.white)
        panel._prepare(page)
        panel._apply_assessment(VisualAssessment(ActivityLabel.DIRECT_PROGRESS, "Previous page", "Figure 2"))
        assert panel.save_image.isEnabled() and session.progress.note not in panel.prompt
        current = ActivitySnapshot("chrome.exe", "[1706.03762] Attention Is All You Need - Google Chrome")
        panel._sample()
        assert panel.image.isNull() and not panel.save_image.isEnabled()
        assert "Previous page" not in panel.summary.text()
        panel._sample()
        panel._sample()
        assert panel.last_label == ActivityLabel.DIRECT_PROGRESS
        assert panel.indicator.status.text() == "On task"
        assert session.progress.note == "Page 4, Equation (1)"
    finally:
        panel.shutdown()
        window.close()


def test_english_focus_panel_keeps_progress_and_long_question_readable(tmp_path):
    app = QApplication.instance() or QApplication(["reading", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "reading.sqlite3"))
    session.set_goal(TITLE, STEP, "Page 4, Figure 2. Paused at Equation (1).")
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    try:
        window.show()
        window.showMinimized()
        panel._open_details()
        panel._apply_assessment(VisualAssessment(
            ActivityLabel.DIRECT_PROGRESS, "Reading the sections on scaled dot-product attention.",
            "Section 3.2.1 explains scaling and its effect on softmax gradients. "
            "Section 3.2.2 and Figure 2 show how separate projections feed parallel attention heads.",
        ))
        app.processEvents()
        assert session.progress.note in panel.goal_context.text()
        assert session.progress.note not in panel._goal()
        assert panel.summary.height() >= panel.summary.heightForWidth(panel.summary.width())
        assert panel.mode.mapToGlobal(panel.mode.rect().bottomLeft()).y() < panel.start.mapToGlobal(
            panel.start.rect().topLeft()).y()
        session.set_goal(TITLE, STEP, "Page 5, Section 3.3.")
        panel._sync_goal()
        assert "Page 5" in panel.goal_context.text()
        panel._open_delegation()
        field = window.question_input
        app.processEvents()
        initial_height = field.height()
        field.setText(QUESTION)
        app.processEvents()
        assert field.text() == QUESTION and field.height() > initial_height
        assert field.verticalScrollBar().value() == 0
        QTest.keyClick(field, Qt.Key.Key_Return, Qt.KeyboardModifier.ShiftModifier)
        assert "\n" in field.text() and not session.jobs
        field.clear()
        app.processEvents()
        assert field.height() == initial_height
    finally:
        panel.shutdown()
        window.close()
