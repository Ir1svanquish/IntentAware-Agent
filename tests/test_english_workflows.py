"""English desktop title routing and interruption recovery, with no native input."""

import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from intentaware.activity.models import ActivitySnapshot, CaptureResult
from intentaware.activity.vision import VisualAssessment, vision_config
from intentaware.contracts import ActivityContext, ActivityLabel, Goal
from intentaware.localization import get_language, set_language
from intentaware.memory.store import SQLiteStore
from intentaware.nlp.local import LocalActivityClassifier, LocalTaskRecognizer, classify_matching_foreground
from intentaware.session import DesktopSession
from intentaware.ui.theme import DARK, LIGHT
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow, WORKBENCH


REPORT = Goal("Write the Q3 Customer Retention Report", "Summarize changes in renewal rates.")
BUG = Goal("Fix the CSV importer in parcel-tracker", "Handle quoted commas in main.py and rerun the test.")


@pytest.fixture(autouse=True)
def english():
    previous = get_language()
    set_language("en")
    yield
    set_language(previous)


@pytest.mark.parametrize("app,title", [
    ("WINWORD.EXE", "Q3 Customer Retention Report.docx - Word"),
    ("WINWORD.EXE", "Q3_Customer_Retention_Report.docx - Microsoft Word"),
    ("WINWORD.EXE", "Q3 - Customer Retention Report.docx - Word"),
    ("chrome.exe", "Q3 Customer Retention Report - Google Docs - Google Chrome"),
    ("POWERPNT.EXE", "Q3 Customer Retention Report.pptx - PowerPoint"),
    ("msedge.exe", "Q3 Customer Retention Report - Google Slides - Microsoft Edge"),
])
def test_named_report_in_editors_and_browser(app, title):
    window = ActivitySnapshot(app, title)
    result = classify_matching_foreground(window, REPORT)
    assert result and result.label == ActivityLabel.DIRECT_PROGRESS
    suggestion = LocalTaskRecognizer().infer(window)
    assert "Retention" in suggestion.title


@pytest.mark.parametrize("app,title", [
    ("WINWORD.EXE", "Q2 Customer Retention Report.docx - Word"),
    ("chrome.exe", "Report - Google Docs - Google Chrome"),
    ("chrome.exe", "Q3 Customer Retention Report - Google Search - Google Chrome"),
    ("chrome.exe", "Q3 Customer Retention Report.docx - Google Search - Google Chrome"),
    ("chrome.exe", "Q3 Customer Retention Report.pdf - Google Search - Google Chrome"),
    ("chrome.exe", "Q3 Customer Retention Report - Google Docs - Incognito"),
    ("chrome.exe", "Q3 Customer Retention Report - Google Docs - YouTube - Google Chrome"),
])
def test_report_lookalikes_do_not_bypass_visual_check(app, title):
    assert classify_matching_foreground(ActivitySnapshot(app, title), REPORT) is None


@pytest.mark.parametrize("step", ["Finish the summary.", "Compare the results with Q2."])
def test_quarter_difference_beats_three_shared_keywords(step):
    goal = Goal("Write the Q3 Customer Retention Analysis", step)
    title = "Q2 Customer Retention Analysis.docx - Word"
    assert classify_matching_foreground(ActivitySnapshot("WINWORD.EXE", title), goal) is None


@pytest.mark.parametrize("project", ["recipe-book", "parcel-tracker-archive"])
def test_same_filename_in_other_workspace_is_not_progress(project):
    window = ActivitySnapshot("Code.exe", f"main.py - {project} - Visual Studio Code")
    assert classify_matching_foreground(window, BUG) is None
    suggestion = LocalTaskRecognizer().infer(window)
    result = LocalActivityClassifier().classify(ActivityContext(BUG, suggestion.activity))
    assert result.label != ActivityLabel.DIRECT_PROGRESS


@pytest.mark.parametrize("theme,palette", [("light", LIGHT), ("dark", DARK)])
def test_code_reference_detour_and_return(tmp_path, monkeypatch, theme, palette):
    app = QApplication.instance() or QApplication(["workflow", "-platform", "offscreen"])
    database = tmp_path / "workflow.sqlite3"
    session = DesktopSession(SQLiteStore(database))
    session.store.set_setting("appearance", theme)
    bookmark = "Reproduced the failure in parse_row, line 14."
    session.set_goal(BUG.title, BUG.next_step, bookmark)
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    editor = ActivitySnapshot("Code.exe", "main.py - parcel-tracker [WSL: Ubuntu] - Visual Studio Code")
    help_tab = ActivitySnapshot("chrome.exe", "csv — Python Documentation - Google Chrome")
    recipe = ActivitySnapshot("chrome.exe", "Blueberry muffins - Google Chrome")
    captures = []
    alerts = []
    clock = 0.0
    frame = QImage(80, 60, QImage.Format.Format_RGB32)
    frame.fill(0xffffffff)

    def assess(image, *, automatic_context):
        captures.append(current)
        label = (ActivityLabel.NECESSARY_PREPARATION if current == help_tab
                 else ActivityLabel.OPTIONAL_EXPLORATION)
        panel._apply_assessment(VisualAssessment(label, current.window_title, "Test observation"))

    try:
        panel.config = vision_config("http://127.0.0.1:11434/v1", "fixture", "")
        panel._set_alert_settings(0, False)
        monkeypatch.setattr(panel, "_observe_front", lambda: CaptureResult(current))
        monkeypatch.setattr(panel, "_grab", lambda: frame)
        monkeypatch.setattr(panel, "_prepare", assess)
        monkeypatch.setattr(panel, "_attention", lambda: alerts.append(current))
        monkeypatch.setattr("intentaware.ui.vision_preview.monotonic", lambda: clock)
        window.show()
        window.start_focus_button.click()
        panel.delay.stop()
        app.processEvents()
        for current, light, color in [(editor, "On task", "positive"), (help_tab, "Preparing", "warning"),
                                      (recipe, "Possible detour", "error"), (editor, "On task", "positive")]:
            for _ in range(3):
                clock += 1.0
                panel._sample()
            assert panel.indicator.status.text() == light
            if current == help_tab:
                assert not captures and window._current_visual_result().source == "foreground"
            for widget in (window.classification_title, panel.summary):
                assert widget.palette().windowText().color().name().upper() == palette[color]
            if current == recipe:
                panel._open_details()
                panel.navigation.setCurrentIndex(WORKBENCH + 1)
                window.detour_button.click()
                assert session.detours[0].text == recipe.window_title
                window.resume_button.click()
                assert bookmark in window.progress_label.text()
                assert BUG.next_step in window.task_next_step.text()
                panel.reject()
        assert captures == [recipe]
        assert alerts == [recipe]
    finally:
        panel.shutdown()
        window.close()
    restored = DesktopSession(SQLiteStore(database))
    try:
        assert restored.goal.title == BUG.title
        assert restored.progress.note == bookmark
        assert restored.detours[0].text == recipe.window_title
    finally:
        restored.close()
