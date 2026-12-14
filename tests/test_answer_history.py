"""Local answer storage, checkpoint privacy and restart behaviour."""

import sqlite3

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox

from intentaware.contracts import Condition, DelegationResult, JobStatus, Source
from intentaware.delegation.compatible import CompatibleDelegator
from intentaware.localization import get_language, set_language
from intentaware.memory.store import SQLiteStore
from intentaware.model_service import model_service_config
from intentaware.session import DesktopSession
from intentaware.ui.history import HistoryDialog
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow


URL = "https://docs.python.org/3/library/argparse.html"


class LocalAnswer:
    metadata = {"model": "sample-model", "search_provider": "native"}

    def run(self, question, cancel):
        return DelegationResult("Confidential answer " + question + " [来源 1]", (Source("Docs", URL),))


def completed(session, question):
    job = session.submit_delegation(question)
    session._pending[job.id][0].result(timeout=2)
    session.poll()
    return job


def test_ready_is_hidden_until_delivery_even_after_two_restarts(tmp_path):
    path = tmp_path / "history.db"
    first = DesktopSession(SQLiteStore(path), delegator=LocalAnswer())
    first.set_goal("Task", "Next")
    one = completed(first, "one")
    two = completed(first, "two")
    first.close()
    assert one.status == two.status == JobStatus.READY

    second = DesktopSession(SQLiteStore(path), delegator=LocalAnswer())
    try:
        assert [j.id for j in second.jobs] == [one.id, two.id]
        assert not second._pending
        assert second.store.answer_history() == second.store.answer_history("Confidential") == []
        second.cancel_job(one.id)
        assert second.checkpoint() == 1
        assert second.checkpoint() == 0
        assert second.jobs[1].result == two.result
        assert second.jobs[1].status == JobStatus.DELIVERED
        assert not any(e.job_id for e in second.events)
        assert [j.id for j, _ in second.store.answer_history("TWO")] == [two.id]
        export = tmp_path / "events.jsonl"
        second.store.export_events(export)
        text = export.read_text(encoding="utf-8")
        assert "Confidential" not in text and URL not in text and "two" not in text
    finally:
        second.close()
    third = DesktopSession(SQLiteStore(path))
    try:
        assert len(third.jobs) == 1 and third.jobs[0].id == two.id
        assert third.jobs[0].result == two.result
        assert third.jobs[0].model == "sample-model" and third.jobs[0].search_provider == "native"
        assert third.checkpoint() == 0
        third.start_goal("Other", "First")
        assert not third.jobs and third.store.answer_history("Task")[0][1] == "Task"
    finally:
        third.close()


def test_recent_limit_does_not_hide_pending_or_other_tasks_and_search_is_literal(tmp_path):
    path = tmp_path / "history.db"
    first = DesktopSession(SQLiteStore(path), delegator=LocalAnswer())
    first.set_goal("First task", "Next")
    pending = completed(first, "waiting")
    for n in range(9):
        first.reveal_job(completed(first, f"test_% {n}").id)
    first.close()
    session = DesktopSession(SQLiteStore(path))
    try:
        assert len(session.jobs) == 6 and session.jobs[0].id == pending.id
        assert len(session.store.answer_history("_%")) == 9
        assert session.store.answer_history("' OR 1=1 --") == []
        assert session.store.answer_history("sample-model", limit=2, offset=2)[0][0].question == "test_% 6"
        session.reveal_job(pending.id)
        session.set_goal("Corrected goal", "Next")
        assert len(session.store.answer_history("corrected")) == 10
        session.start_goal("Second", "Start")
        assert not session.jobs and len(session.store.answer_history()) == 10
        session.remove_history_item(pending.id)
        assert session.store.answer_history("waiting") == []
    finally:
        session.close()


def test_settings_and_experiments_do_not_erase_or_mix_history(tmp_path):
    path = tmp_path / "history.db"
    saved = DesktopSession(SQLiteStore(path), delegator=LocalAnswer(), condition=Condition.I)
    saved.set_goal("Task", "Next")
    old = completed(saved, "Saved")
    saved.set_history_enabled(False)
    completed(saved, "Private")
    saved.close()
    for flags in ({"demo_mode": True}, {"allow_history": False}, {"condition": Condition.G}):
        sample = DesktopSession(SQLiteStore(path), delegator=LocalAnswer(), **flags)
        try:
            assert not sample.history_available and not sample.jobs
            sample.set_history_enabled(True)
            if sample.delegation_enabled:
                sample.reveal_job(completed(sample, "experiment").id)
        finally:
            sample.close()
    normal = DesktopSession(SQLiteStore(path))
    try:
        assert not normal.keep_history
        assert [j.id for j in normal.jobs] == [old.id]
        assert len(normal.store.answer_history()) == 1
    finally:
        normal.close()


def test_close_collects_completed_work_but_does_not_replay_unfinished_questions(tmp_path):
    class Partial(LocalAnswer):
        def run(self, question, cancel):
            if question == "unfinished":
                cancel.wait(3)
            return super().run(question, cancel)

    path = tmp_path / "history.db"
    first = DesktopSession(SQLiteStore(path), delegator=Partial())
    first.set_goal("Task", "")
    ready = first.submit_delegation("done")
    first._pending[ready.id][0].result(timeout=2)
    unfinished = first.submit_delegation("unfinished")
    first.close()
    assert unfinished.status == JobStatus.CANCELLED
    second = DesktopSession(SQLiteStore(path))
    try:
        assert [j.id for j in second.jobs] == [ready.id] and not second._pending
        assert second.checkpoint() == 1
    finally:
        second.close()


def test_history_write_failure_rolls_back_events_and_allows_retry(tmp_path):
    path = tmp_path / "history.db"
    session = DesktopSession(SQLiteStore(path), delegator=LocalAnswer())
    try:
        session.set_goal("Task", "Next")
        job = session.submit_delegation("Test")
        session._pending[job.id][0].result(timeout=2)
        with sqlite3.connect(path) as db:
            db.execute("CREATE TRIGGER block BEFORE INSERT ON delegation_history "
                       "BEGIN SELECT RAISE(ABORT, 'write error'); END")
            with pytest.raises(sqlite3.IntegrityError):
                session.poll()
            assert job.status == JobStatus.RUNNING and job.id in session._pending
            assert not any(e.name == "delegation_completed" for e in session.events)
            db.execute("DROP TRIGGER block")
            session.poll()
            db.execute("CREATE TRIGGER block BEFORE UPDATE ON delegation_history "
                       "BEGIN SELECT RAISE(ABORT, 'write error'); END")
            with pytest.raises(sqlite3.IntegrityError):
                session.checkpoint()
            assert job.status == JobStatus.READY and not session.store.answer_history()
            assert not any(e.name == "checkpoint_reached" for e in session.events)
            db.execute("DROP TRIGGER block")
            assert session.checkpoint() == 1
    finally:
        session.close()


def test_history_dialog_after_restart_keeps_links_and_rechecks_delete(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication(["test", "-platform", "offscreen"])
    path = tmp_path / "history.db"
    first = DesktopSession(SQLiteStore(path), delegator=LocalAnswer())
    first.set_goal("My paper", "Related work")
    first.reveal_job(completed(first, "old question").id)
    completed(first, "pending")
    first.close()

    language = get_language()
    set_language("en")
    model = CompatibleDelegator(model_service_config("https://provider.example/v1", "test", ""))
    session = DesktopSession(SQLiteStore(path), delegator=model)
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    try:
        window.show()
        window.showMinimized()
        app.processEvents()
        assert panel.indicator.request_count.text() == "1"
        panel.indicator.delegation_button.click()
        assert window._selected_job().status == JobStatus.READY
        assert "Confidential" not in window.job_result.toPlainText()
        assert window.history_button.isVisible()
        window.question_input.setText("Unsent")
        dialog = HistoryDialog(panel, session, "dark")
        dialog.show()
        app.processEvents()
        assert dialog.items.count() == 1
        assert dialog.answer.document().find("[来源 1]").charFormat().anchorHref() == URL
        dialog.copy.click()
        assert URL in app.clipboard().text()
        dialog.search.setText("pending")
        QTest.keyClick(dialog.search, Qt.Key.Key_Return)
        assert not dialog.items.count() and not dialog.answer.toPlainText()
        dialog.search.setText("OLD")
        QTest.keyClick(dialog.search, Qt.Key.Key_Return)
        assert dialog.items.count() == 1
        monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.No)
        dialog.remove.click()
        assert len(session.store.answer_history()) == 1
        monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
        dialog.remove.click()
        assert not session.store.answer_history() and dialog.items.count() == 0
        dialog.reject()
        window._refresh_jobs()
        assert window.question_input.text() == "Unsent"
        assert len(session.jobs) == 1 and session.jobs[0].status == JobStatus.READY
        window.checkpoint_button.click()
        assert URL in window.job_result.toPlainText() and not panel.indicator.request_count.isVisible()
        window.save_delegations.click()
        assert not session.keep_history
    finally:
        panel.shutdown()
        window.close()
        set_language(language)
