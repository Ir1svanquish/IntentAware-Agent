"""Deterministic headless tests for one-shot requests and repeated views."""

from concurrent.futures import Future
from dataclasses import replace

import pytest
from PySide6.QtCore import QRect
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from intentaware.activity.models import ActivitySnapshot, CaptureResult
from intentaware.activity.vision import ChangeGate, RecentViews, VisualAssessment, view_key, vision_config
from intentaware.codex_cli import codex_command
from intentaware.contracts import ActivityLabel, Goal
from intentaware.localization import tr
from intentaware.memory.store import SQLiteStore
from intentaware.nlp.errors import NlpTimeoutError
from intentaware.nlp.local import classify_matching_foreground
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow


GOAL = Goal("Fix the CSV importer in parcel-tracker", "Handle quoted commas in main.py.")
FIRST = ActivitySnapshot("chrome.exe", "CSV parser settings - Google Chrome")
EDITOR = ActivitySnapshot("Code.exe", "main.py - parcel-tracker - Visual Studio Code")
REFERENCE = VisualAssessment(ActivityLabel.NECESSARY_PREPARATION, "Checking examples", "A CSV reference")


@pytest.mark.parametrize("search", [True, False])
def test_one_shot_transport_retains_login_and_privacy(tmp_path, search):
    args = codex_command(tmp_path / "codex.exe", str(tmp_path), "selected", web_search=search)
    provider = next(x for x in args if x.startswith("model_providers.ia_https="))
    assert 'model_provider="ia_https"' in args
    assert "requires_openai_auth=true" in provider and "supports_websockets=false" in provider
    assert "base_url" not in provider and "api_key" not in provider
    assert {"--ephemeral", "--ignore-user-config", "read-only", "shell_tool", "apps"} <= set(args)
    assert ('web_search="live"' if search else 'web_search="disabled"') in args


def test_only_the_indicator_pixels_can_differ():
    image = QImage(180, 120, QImage.Format.Format_RGB32)
    image.fill(QColor("white"))
    rect = QRect(130, 80, 50, 20)
    context = ("chrome", "CSV examples")
    key = view_key(context, image, rect)
    image.setPixelColor(134, 83, QColor("red"))
    assert view_key(context, image, rect) == key
    assert view_key(("chrome", "Another tab"), image, rect) != key
    assert view_key(("", ""), image, rect) is None
    assert view_key(context, image, QRect()) != key
    image.setPixelColor(129, 83, QColor("black"))
    assert view_key(context, image, rect) != key


def test_recent_results_are_bounded_and_expire_without_refresh_on_use():
    views = RecentViews()
    views.remember(b"uncertain", VisualAssessment(ActivityLabel.UNCLEAR, "Unknown", "Loading"), 0)
    views.remember(None, REFERENCE, 0)
    assert not views
    for i in range(7):
        views.remember(bytes([i]), REFERENCE, i)
    assert views.get(bytes([0])) is None
    assert views.get(bytes([6])) == REFERENCE
    views.expire(96)
    assert not views


@pytest.fixture
def desktop(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication(["focus-test", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "local.sqlite3"))
    session.set_goal(GOAL.title, GOAL.next_step)
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    panel._set_alert_settings(0, False)
    panel.config = vision_config("http://127.0.0.1:11434/v1", "test", "")
    window.showMinimized()
    app.processEvents()
    frame = QImage(640, 360, QImage.Format.Format_RGB32)
    frame.fill(QColor("white"))
    state = {"time": 0.0, "front": CaptureResult(FIRST), "requests": [], "frame": frame}

    def submit(*args):
        response = Future()
        state["requests"].append(response)
        return response

    def visit(snapshot, time):
        state["front"] = CaptureResult(snapshot)
        for tick in (time, time + 1):
            state["time"] = tick
            panel._sample()

    monkeypatch.setattr(panel.executor, "submit", submit)
    monkeypatch.setattr("intentaware.ui.vision_preview.monotonic", lambda: state["time"])
    monkeypatch.setattr(panel, "_observe_front", lambda: state["front"])
    monkeypatch.setattr(panel, "_foreground_app", lambda: "chrome.exe")
    monkeypatch.setattr(panel, "_grab", lambda: frame)
    monkeypatch.setattr(panel, "_indicator_pixels", lambda image: QRect())
    try:
        yield panel, visit, state
    finally:
        panel.shutdown()
        window.close()


def test_return_before_cooldown_reuses_result_but_manual_refresh_is_fresh(desktop):
    panel, visit, state = desktop
    visit(FIRST, 0)
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    visit(EDITOR, 2)
    assert panel.last_label == ActivityLabel.DIRECT_PROGRESS
    visit(FIRST, 4)
    assert panel.last_label == REFERENCE.label
    assert panel.save_image.isEnabled() and len(state["requests"]) == 1
    panel._capture_once()
    assert len(state["requests"]) == 2


@pytest.mark.parametrize("changed", ["content", "goal", "model", "allowlist", "pause", "excluded", "expired"])
def test_old_answer_is_never_reused_across_boundaries(desktop, changed):
    panel, visit, state = desktop
    visit(FIRST, 0)
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    visit(EDITOR, 2)
    if changed == "content":
        state["frame"].setPixelColor(200, 100, QColor("blue"))
    elif changed == "goal":
        panel.session.set_goal("Compare two cookbook editions", "Find the second edition.")
    elif changed == "model":
        panel._set_vision_config(vision_config("http://127.0.0.1:11434/v1", "different", ""))
    elif changed == "allowlist":
        panel._set_allowed_apps(["chrome"])
    elif changed == "pause":
        panel._reset()
    elif changed == "excluded":
        state["front"] = CaptureResult(None, "excluded")
        panel._sample()
    visit(FIRST, 94 if changed == "expired" else 12)
    assert len(state["requests"]) == 2 and panel.last_label is None


def test_cancelled_answer_does_not_enter_cache(desktop):
    panel, visit, state = desktop
    visit(FIRST, 0)
    visit(EDITOR, 2)
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    assert panel.last_label == ActivityLabel.DIRECT_PROGRESS and not panel.recent
    visit(FIRST, 12)
    assert len(state["requests"]) == 2


def _page(offset):
    # Pale text on white after shrinking an entire page to 96 x 54.
    return b"".join(bytes([224 if (x + y + offset) % 12 == 0 else 248]) * 3
                    for y in range(54) for x in range(96))


def test_page_turns_require_settling_even_when_the_page_is_mostly_white():
    gate = ChangeGate()
    gate.accept(_page(0), 0)
    for tick in range(16, 22):
        assert not gate.update(_page(1 + tick % 2), tick)
    assert not gate.update(_page(2), 22)
    assert gate.update(_page(2), 23)
    assert not gate.update(_page(2), 45)


@pytest.mark.parametrize("effect", ["brightness", "widget", "toolbar"])
def test_incidental_changes_do_not_request_a_new_assessment(effect):
    original = _page(0)
    altered = bytearray(original)
    if effect == "brightness":
        altered = bytearray(value - 22 for value in original)
    else:
        width, height = (26, 14) if effect == "widget" else (96, 5)
        for y in range(height):
            for x in range(width):
                p = (96 * y + x) * 3
                altered[p:p + 3] = bytes([0 if x % 2 else 255]) * 3
    gate = ChangeGate()
    gate.accept(original, 0)
    for tick in (16, 20, 36):
        assert not gate.update(bytes(altered), tick)


def test_late_red_result_cannot_interrupt_a_new_page_in_the_same_tab(desktop, monkeypatch):
    panel, visit, state = desktop
    monkeypatch.setattr(panel, "_attention", lambda: pytest.fail("stale alert"))
    visit(FIRST, 0)
    state["frame"].fill(QColor("lightblue"))
    state["requests"][0].set_result(VisualAssessment(ActivityLabel.OPTIONAL_EXPLORATION, "Old", "Old"))
    panel._poll_result()
    assert panel.last_label is None and not panel.recent and panel.image.isNull()
    visit(FIRST, 10)
    assert len(state["requests"]) == 1
    visit(FIRST, 16)
    assert len(state["requests"]) == 2
    state["requests"][1].set_result(REFERENCE)
    panel._poll_result()
    assert panel.last_label == REFERENCE.label


def test_failed_analysis_retries_the_preview_once_without_a_new_capture(desktop, monkeypatch):
    panel, visit, state = desktop
    visit(FIRST, 0)
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    assert panel.workbench._visual_result
    state["frame"].fill(QColor("lightblue"))
    visit(FIRST, 16)
    visit(FIRST, 18)
    assert panel.workbench._visual_result is None
    state["requests"][1].set_exception(NlpTimeoutError("Timed out"))
    panel._poll_result()
    panel.open_panel()
    assert panel.problem and panel.retry.isVisible()
    monkeypatch.setattr(panel, "_grab", lambda: pytest.fail("retry must reuse preview"))
    panel.retry.click()
    panel.retry.click()
    assert len(state["requests"]) == 3 and panel.retry.isHidden() and not panel.problem
    state["requests"][2].set_result(REFERENCE)
    panel._poll_result()
    assert panel.last_label == REFERENCE.label and panel.retry.isHidden()


def test_task_change_invalidates_retry(desktop):
    panel, visit, state = desktop
    visit(FIRST, 0)
    state["requests"][0].set_exception(NlpTimeoutError("Timed out"))
    panel._poll_result()
    panel.session.set_goal("Review the abstract", "Read page 2.")
    panel.retry.click()
    assert len(state["requests"]) == 1 and panel.retry.isHidden() and panel.image.isNull()


def test_missing_required_key_skips_vision_but_keeps_local_and_manual_features(desktop, monkeypatch):
    panel, visit, state = desktop
    panel._set_vision_config(replace(panel.config, requires_key=True))
    monkeypatch.setattr(panel, "_grab", lambda: pytest.fail("automatic vision not configured"))
    visit(FIRST, 0)
    assert "key" in panel.indicator.status.text().lower()
    visit(EDITOR, 3)
    assert panel.last_label == ActivityLabel.DIRECT_PROGRESS
    panel._prepare(state["frame"], manual=True)
    assert not state["requests"] and panel.save_image.isEnabled()


def test_local_details_stay_compact_until_a_screenshot_or_another_page_is_opened(desktop):
    panel, visit, state = desktop
    full = panel.height()
    visit(EDITOR, 0)
    panel._open_details()
    assert not panel.preview.isVisible() and not panel.save_image.isVisible()
    assert panel.height() < full and panel.summary.isVisible()
    panel.reject()
    visit(FIRST, 5)
    QApplication.processEvents()
    panel._open_details()
    assert panel.height() >= full and panel.preview.isVisible()
    panel.reject()
    visit(EDITOR, 8)
    panel._open_delegation()
    assert panel.height() >= full


def test_privacy_change_during_local_recheck_drops_response(desktop, monkeypatch):
    panel, visit, state = desktop
    visit(FIRST, 0)
    def switch():
        state["front"] = CaptureResult(None, "excluded")
        return state["frame"]
    monkeypatch.setattr(panel, "_grab", switch)
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    assert panel.image.isNull() and not panel.recent and panel.last_label is None


def test_open_details_pauses_capture_even_when_a_request_completes(desktop, monkeypatch):
    panel, visit, state = desktop
    visit(FIRST, 0)
    panel._open_details()
    monkeypatch.setattr(panel, "_grab", lambda: pytest.fail("capture while paused"))
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    assert panel.last_label == REFERENCE.label


def test_only_a_current_request_reports_elapsed_time(desktop):
    panel, visit, state = desktop
    visit(FIRST, 0)
    assert panel.indicator.status.text() == tr("正在分析")
    state["time"] = 6.1
    panel._poll_result()
    assert panel.indicator.status.text() == tr("正在分析 · {0}秒", 5)
    visit(EDITOR, 7)
    panel._poll_result()
    assert panel.indicator.status.text() == tr("专注推进")


@pytest.mark.parametrize("new", [CaptureResult(EDITOR), CaptureResult(None, "excluded")])
def test_result_after_a_switch_is_dropped_before_the_next_tick(desktop, new):
    panel, visit, state = desktop
    visit(FIRST, 0)
    state["front"] = new
    state["requests"][0].set_result(REFERENCE)
    panel._poll_result()
    assert panel.last_label is None and not panel.recent and panel.image.isNull()


def test_manual_hotkey_skips_private_tab_even_in_allowed_browser(desktop, monkeypatch):
    panel, _, state = desktop
    panel._set_allowed_apps(["chrome"])
    state["front"] = CaptureResult(None, "excluded")
    monkeypatch.setattr(panel, "_grab", lambda: pytest.fail("private capture"))
    panel._capture_once()
    assert not state["requests"] and panel.image.isNull()


def test_exclusion_during_capture_prevents_upload(desktop, monkeypatch):
    panel, visit, state = desktop
    def switch():
        state["front"] = CaptureResult(None, "excluded")
        return state["frame"]
    monkeypatch.setattr(panel, "_grab", switch)
    visit(FIRST, 0)
    assert not state["requests"] and panel.image.isNull()


@pytest.mark.parametrize("title,related", [
    ("csv — CSV File Reading and Writing — Python Documentation - Google Chrome", True),
    ("csv — CSV File Reading and Writing — Python 3.13.1 documentation — Mozilla Firefox", True),
    ("functools — Higher-order functions — Python Documentation - Google Chrome", False),
    ("csv — CSV File Reading and Writing — Python Documentation - YouTube - Google Chrome", False),
    ("csv — CSV File Reading and Writing — Python Documentation - Incognito", False),
])
def test_specific_reference_title_can_avoid_a_screenshot(title, related):
    result = classify_matching_foreground(ActivitySnapshot("chrome.exe", title), GOAL)
    if related:
        assert result and result.label == ActivityLabel.NECESSARY_PREPARATION
    else:
        assert result is None
