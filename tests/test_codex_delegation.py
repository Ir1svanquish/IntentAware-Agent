from concurrent.futures import CancelledError
import json
from pathlib import Path
import subprocess
from threading import Event

import pytest


def test_codex_delegation_uses_existing_auth_and_returns_public_sources(monkeypatch):
    from intentaware import codex_cli
    from intentaware.delegation.codex import CodexDelegator

    def respond(process, prompt, *, timeout):
        command, directory = process.command, process.directory
        assert "--ephemeral" in command and "--ignore-user-config" in command
        assert command[command.index("--sandbox") + 1] == "read-only"
        assert 'web_search="live"' in command
        assert {"shell_tool", "unified_exec", "apps", "plugins"} <= set(command)
        assert command[command.index("--model") + 1] == "catalog-choice"
        assert "--image" not in command and command[-1] == "-"
        assert "What is the Python release policy?" in prompt
        assert Path(command[command.index("--output-schema") + 1]).is_file()
        method = Path(command[command.index("--output-last-message") + 1])
        assert method.parent == directory
        method.write_text(json.dumps({"answer": "The release policy is documented.", "sources": [
            {"title": "Python Developer's Guide", "url": "https://devguide.python.org/versions/"},
        ]}), encoding="utf-8")

    class CodexProcess:
        returncode = 0
        communicate = respond

        def __init__(self, command, *, cwd, **kwargs):
            self.command, self.directory = command, Path(cwd)
            assert "env" not in kwargs

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

    executable = Path.cwd() / "codex.exe"
    monkeypatch.setattr(codex_cli, "find_codex_executable", lambda: executable)
    monkeypatch.setattr(codex_cli.subprocess, "Popen", CodexProcess)
    result = CodexDelegator("catalog-choice").run("What is the Python release policy?", Event())
    assert result.answer == "The release policy is documented."
    assert result.sources[0].url == "https://devguide.python.org/versions/"


def test_running_codex_delegation_can_be_cancelled(monkeypatch):
    from intentaware import codex_cli
    from intentaware.delegation.codex import CodexDelegator

    cancel = Event()
    killed = Event()

    class CodexProcess:
        def __init__(self, _command, **kwargs):
            self.directory = Path(kwargs["cwd"])

        def __enter__(self):
            return self

        def __exit__(self, *_):
            assert killed.is_set()

        def kill(self):
            killed.set()

        def communicate(self, prompt=None, *, timeout=None):
            if not killed.is_set():
                cancel.set()
                raise subprocess.TimeoutExpired("codex.exe", timeout)

    monkeypatch.setattr(codex_cli, "find_codex_executable", lambda: Path.cwd() / "codex.exe")
    monkeypatch.setattr(codex_cli.subprocess, "Popen", CodexProcess)
    with pytest.raises(CancelledError):
        CodexDelegator("catalog-choice").run("Compare two approaches.", cancel)


@pytest.mark.parametrize("immediate", [False, True])
def test_focus_panel_submits_with_the_selected_persistent_model(tmp_path, monkeypatch, immediate):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QMessageBox

    from intentaware.activity.vision_catalog import ModelChoice
    from intentaware.activity.vision_codex import CodexVision
    from intentaware.codex_cli import load_codex_model
    from intentaware.contracts import Condition, DelegationResult, JobStatus
    from intentaware.delegation.codex import CodexDelegator
    from intentaware.memory.store import SQLiteStore
    from intentaware.session import DesktopSession
    from intentaware.ui.vision_preview import VisionPreview
    from intentaware.ui.window import DELEGATION, SETTINGS, MainWindow

    models = [ModelChoice("shared-a", "Shared A", supports_images=True), ModelChoice("text-b", "Text B")]
    monkeypatch.setattr("intentaware.ui.window.list_codex_delegation_models", lambda: models)
    monkeypatch.setattr("intentaware.ui.vision_preview.find_codex_executable", lambda: Path.cwd() / "codex.exe")
    confirms = []

    def confirm(*args):
        confirms.append(args)
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", confirm)
    release = Event()
    requests = []

    def run(backend, question, cancel):
        requests.append((backend.model, question))
        assert release.wait(3) and not cancel.is_set()
        return DelegationResult("Codex answer")

    monkeypatch.setattr(CodexDelegator, "run", run)
    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    database = tmp_path / "delegation.sqlite3"
    condition = Condition.I if immediate else Condition.D
    session = DesktopSession(SQLiteStore(database), delegator=CodexDelegator(), condition=condition)
    session.set_goal("Private main task", "Private next step")
    window = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, window)
    try:
        window.show()
        window.showMinimized()
        app.processEvents()
        QTest.mouseClick(focus.indicator.delegation_button, Qt.MouseButton.LeftButton)
        assert window.pages.currentIndex() == DELEGATION
        assert focus.navigation.currentIndex() == DELEGATION + 1 and focus.isVisible()
        assert not window.submit_button.isEnabled()
        window.question_input.setText("Compare two public sources")
        QTest.keyClick(window.question_input, Qt.Key.Key_Return)
        assert session.jobs == []
        assert focus.navigation.currentIndex() == DELEGATION + 1 and focus.isVisible()

        window.configure_codex_button.click()
        assert window.pages.currentIndex() == SETTINGS and focus.navigation.currentIndex() == SETTINGS + 1
        assert window._codex_catalog_future.result(timeout=2) == models
        window._poll_codex_models()
        assert not window.codex_model_combo.isEditable()
        assert window.codex_model_combo.currentIndex() == -1
        window.codex_model_combo.setCurrentIndex(0)
        window.codex_model_combo.activated.emit(0)
        assert isinstance(focus.config, CodexVision) and focus.config.model == session.delegator.model == "shared-a"
        assert len(confirms) == 1

        QTest.mouseClick(focus.indicator.delegation_button, Qt.MouseButton.LeftButton)
        assert window.question_input.text() == "Compare two public sources"
        assert window.submit_button.isEnabled()
        QTest.keyClick(window.question_input, Qt.Key.Key_Return)
        assert focus.isVisible() and focus.navigation.currentIndex() == DELEGATION + 1
        job, = session.jobs
        window.codex_model_combo.setCurrentIndex(1)
        window.codex_model_combo.activated.emit(1)
        assert focus.config is None and session.delegator.model == "text-b"
        release.set()
        session._pending[job.id][0].result(timeout=2)
        window._poll()
        assert requests == [("shared-a", "Compare two public sources")]
        if not immediate:
            assert job.status == JobStatus.READY and "Codex answer" not in window.job_result.toPlainText()
            window.checkpoint_button.click()
        assert job.status == JobStatus.DELIVERED and "Codex answer" in window.job_result.toPlainText()
        completed = next(event for event in session.events if event.name == "delegation_completed")
        assert completed.details["model"] == "shared-a"

        window.question_input.setText("Cancel this request")
        window.submit_button.click()
        cancelled = session.jobs[-1]
        window.cancel_button.click()
        assert cancelled.status == JobStatus.CANCELLED and cancelled.result is None
    finally:
        release.set()
        focus.shutdown()
        window.close()

    store = SQLiteStore(database)
    try:
        selected = load_codex_model(store)
        assert selected.id == "text-b" and selected.supports_images is False and selected.vision_allowed
    finally:
        store.close()


def test_legacy_model_shares_after_permission_and_stays_shared_on_restart(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication, QMessageBox

    from intentaware.activity.vision_catalog import ModelChoice
    from intentaware.activity.vision_codex import CodexVision
    from intentaware.codex_cli import LEGACY_CODEX_MODEL_SETTING, load_codex_model
    from intentaware.delegation.codex import CodexDelegator
    from intentaware.memory.store import SQLiteStore
    from intentaware.session import DesktopSession
    from intentaware.ui.vision_preview import VisionPreview
    from intentaware.ui.window import SETTINGS, MainWindow

    models = [ModelChoice("saved-model", "Saved model", supports_images=True)]
    monkeypatch.setattr("intentaware.ui.window.list_codex_delegation_models", lambda: models)
    monkeypatch.setattr("intentaware.ui.vision_preview.find_codex_executable", lambda: Path.cwd() / "codex.exe")
    replies = iter([QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes])
    monkeypatch.setattr(QMessageBox, "question", lambda *_: next(replies))

    app = QApplication.instance() or QApplication(["intentaware", "-platform", "offscreen"])
    database = tmp_path / "shared.sqlite3"
    store = SQLiteStore(database)
    store.set_setting(LEGACY_CODEX_MODEL_SETTING, "saved-model")
    session = DesktopSession(store, delegator=CodexDelegator(load_codex_model(store).id))
    window = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, window)
    try:
        assert focus.config is None
        assert window._codex_catalog_future.result(timeout=2) == models
        window._poll_codex_models()
        assert window.codex_model_combo.currentData() == "saved-model"
        assert window.codex_vision_checkbox.isEnabled() and focus.config is None
        focus.open_panel()
        focus.settings.click()
        app.processEvents()
        assert focus.navigation.currentIndex() == SETTINGS + 1 and window.pages.currentIndex() == SETTINGS
        window.codex_vision_checkbox.click()
        assert focus.config is None and not window.codex_vision_checkbox.isChecked()
        assert session.delegator.model == "saved-model"
        window.codex_vision_checkbox.click()
        assert isinstance(focus.config, CodexVision) and focus.config.model == "saved-model"
        assert load_codex_model(store).vision_allowed
    finally:
        focus.shutdown()
        window.close()

    store = SQLiteStore(database)
    session = DesktopSession(store, delegator=CodexDelegator(load_codex_model(store).id))
    window = MainWindow(session, vision_mode=True)
    focus = VisionPreview(session, window)
    try:
        assert window._codex_catalog_future is None
        assert isinstance(focus.config, CodexVision) and focus.config.model == session.delegator.model
        focus.auto = True
        generation, cancel = focus.generation, focus.cancel_request
        window.codex_vision_checkbox.click()
        assert focus.config is None and session.delegator.model == "saved-model"
        assert focus.generation > generation and cancel.is_set() and focus.auto
        assert not load_codex_model(store).vision_allowed
    finally:
        focus.shutdown()
        window.close()
