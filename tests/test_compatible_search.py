"""Search adapters, evidence handling and the custom model path through the desktop UI."""

from concurrent.futures import CancelledError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Event, Thread
from urllib.error import HTTPError

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from intentaware.contracts import Condition, JobStatus, Source
from intentaware.activity.vision_catalog import _options
from intentaware.delegation import DelegationError, RetrievedDocument, web_search
from intentaware.delegation.codex import CodexDelegator
from intentaware.delegation.compatible import CompatibleDelegator
from intentaware.memory.store import SQLiteStore
from intentaware.model_service import load_model_services, model_service_config
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.vision_model_dialog import VisionModelDialog
from intentaware.ui.window import MainWindow


URL = "https://docs.python.org/3/library/argparse.html#required"
LINK = {"url": URL, "title": "Python documentation"}
CONFIG = model_service_config("https://provider.example/v1", "test-model", "unit-test-key")


def chat(text, **metadata):
    return {"choices": [{"message": {"content": text, **metadata}}]}


@pytest.mark.parametrize("base,model,route,field,response", [
    ("https://api.openai.com/v1", "gpt-example", "responses", "tools", {
        "output": [{"type": "web_search_call"}, {"type": "message", "content": [
            {"type": "output_text", "text": "Answer", "annotations": [{"type": "url_citation", **LINK}]}
        ]}]}),
    ("https://api.openai.com/v1", "gpt-5-search-api", "chat/completions", "web_search_options",
     chat("Answer", annotations=[{"type": "url_citation", "url_citation": LINK}])),
    ("https://openrouter.ai/api/v1", "a/model", "chat/completions", "plugins",
     chat("Answer", annotations=[{"type": "url_citation", "url_citation": LINK}])),
    ("https://api.anthropic.com/v1", "claude-example", "messages", "tools", {"content": [
        {"type": "server_tool_use", "name": "web_search"}, {"type": "text", "text": "Answer",
         "citations": [{"type": "web_search_result_location", **LINK}]}]}),
    ("https://api.perplexity.ai", "sonar", "chat/completions", None, {**chat("Answer"), "citations": [URL]}),
    ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen", "chat/completions", "enable_search",
     {**chat("Answer"), "search_info": {"search_results": [LINK]}}),
    ("https://custom.example/v1", "openai/gpt", "chat/completions", "web_search_options",
     {**chat("Answer"), "citations": [LINK]}),
])
def test_provider_request_and_structured_sources(monkeypatch, base, model, route, field, response):
    def post(endpoint, payload, headers, timeout):
        assert endpoint == base + "/" + route
        assert payload["model"] == model and "question" in json.dumps(payload)
        if route == "messages":
            assert headers["x-api-key"] == "secret" and "Authorization" not in headers
        else:
            assert headers["Authorization"] == "Bearer secret"
        if field:
            assert field in payload
        if route == "responses":
            assert payload["store"] is False
        return json.dumps(response).encode()
    monkeypatch.setattr(web_search, "post_json", post)
    backend = CompatibleDelegator(model_service_config(base, model, "secret"), search="native")
    result = backend.run("question", Event())
    assert result.answer == "Answer"
    assert len(result.sources) == 1 and result.sources[0].url == URL
    assert "secret" not in str(backend.metadata)


def test_sources_keep_correct_numbers_and_deduplicate(monkeypatch):
    response = {**chat("See [3] [1] [2] [4] [5]."), "citations": [
        "http://localhost/private", LINK, "https://example.org/two", URL, "https://example.org/extra"
    ]}
    monkeypatch.setattr(web_search, "post_json", lambda *_: json.dumps(response).encode())
    result = CompatibleDelegator(CONFIG, "native").run("question", Event())
    assert [s.url for s in result.sources] == ["https://example.org/two", URL]
    assert result.answer.count("[来源 1]") == 1 and result.answer.count("[来源 2]") == 2
    assert "[5]" not in result.answer and "仅显示前两条" in result.answer
    assert web_search._bind_sources(f"See [Python]({URL})", [LINK]).answer == "See [来源 1]"
    inline = web_search._bind_sources("Use `items[1]` here[2].", [LINK, "https://example.org/two"])
    assert inline.answer == "Use `items[1]` here[来源 1]."
    assert inline.sources[0].url == "https://example.org/two"


@pytest.mark.parametrize("url", ["file:///tmp/page", "javascript:alert(1)", "http://127.0.0.1/",
                                "http://user:pass@site.net", "https://host.example:99999",
                                "https://site.net/\nX", "https://[", "https://intranet.local"])
def test_prose_and_invalid_metadata_are_not_citations(url):
    with pytest.raises(DelegationError, match="网页检索"):
        web_search._bind_sources("I searched the web: https://example.com", [url])


@pytest.mark.parametrize("code,expected", [(400, "网页检索"), (401, "API key"), (429, "429"), (503, "503")])
def test_search_errors_are_sanitised_and_never_trigger_a_second_request(monkeypatch, code, expected):
    called = []
    def fail(*args):
        called.append(args[0])
        raise HTTPError("https://secret.example", code, "unit-test-key", {}, None)
    monkeypatch.setattr(web_search, "post_json", fail)
    with pytest.raises(DelegationError, match=expected) as exc:
        CompatibleDelegator(CONFIG, "native").run("query", Event())
    assert "unit-test-key" not in str(exc.value)
    assert called == [CONFIG.endpoint]


def test_cancelled_search_never_submits_or_delivers(monkeypatch):
    cancel = Event()
    def post(*_):
        cancel.set()
        return b"{}"
    monkeypatch.setattr(web_search, "post_json", post)
    with pytest.raises(CancelledError):
        CompatibleDelegator(CONFIG, "native").run("question", cancel)
    monkeypatch.setattr(web_search, "post_json", lambda *_: pytest.fail("unexpected request"))
    with pytest.raises(CancelledError):
        CompatibleDelegator(CONFIG, "native").run("question", cancel)
    with pytest.raises(CancelledError):
        CompatibleDelegator(CONFIG, "public").run("question", cancel)


def test_public_retrieval_blocks_unverifiable_quotes(monkeypatch):
    doc = RetrievedDocument("S1", "Python", URL, "", "Set required=True.")
    monkeypatch.setattr(web_search.PublicWebRetriever, "retrieve", lambda *a, **k: [doc])
    monkeypatch.setattr(web_search.OpenAICompatibleClient, "complete_json", lambda *a, **k: {
        "claims": [{"source_id": "S1", "answer": "made up answer", "quote": "made up quote"}]})
    with pytest.raises(DelegationError, match="引用"):
        CompatibleDelegator(CONFIG, "public").run("query", Event())


def test_model_catalog_rejection_disables_native_search_only_and_survives_reload(tmp_path, monkeypatch):
    options = _options([
        {"id": "unsupported", "input_modalities": ["text"],
         "capabilities": {"server_tools": {"web_search": {"supported": False}}}},
        {"id": "maybe"}, {"id": "enabled", "supports_web_search": True, "input_modalities": ["text", "image"]}
    ], "id")
    assert [m.supports_web_search for m in options] == [False, None, True]
    monkeypatch.setattr("intentaware.ui.vision_model_dialog.list_service_models", lambda *a, **k: options)
    app = QApplication.instance() or QApplication(["test", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "desktop.db"), delegator=CodexDelegator())
    session.set_goal("Report", "Write results")
    window = MainWindow(session, vision_mode=True)
    try:
        window.show()
        window.delegation_nav.click()
        dialog = VisionModelDialog(window, None, role="delegation", allow_both=True)
        dialog.url.setText("http://localhost:11434/v1")
        dialog._load_models()
        dialog.future.result(timeout=2)
        dialog._poll_models()
        assert "3" in dialog.capabilities.text()
        dialog.model.setCurrentIndex(2)
        assert "支持图片" in dialog.capabilities.text() and "支持原生联网" in dialog.capabilities.text()
        dialog.both.setChecked(True)
        dialog.model.setCurrentIndex(0)
        assert "仅文本" in dialog.capabilities.text() and "不支持原生联网" in dialog.capabilities.text()
        assert not dialog.both.isEnabled() and dialog.roles == ("delegation",)
        dialog.model.setEditText("custom")
        assert not dialog.capabilities.text() and dialog.both.isEnabled()
        dialog.model.setCurrentIndex(1)
        assert "未声明" in dialog.capabilities.text()
        dialog.model.setCurrentIndex(0)
        dialog._apply()
        assert window._perform(lambda: window.apply_model_service(dialog.config, dialog.roles))
        saved = load_model_services(session.store)["delegation"]
        assert saved.supports_web_search is False
        window.question_input.setText("Keep this question")
        window.search_mode.setCurrentIndex(window.search_mode.findData("native"))
        assert not window.submit_button.isEnabled() and "不支持" in window.delegation_mode_hint.text()
        window.question_input.returnPressed.emit()
        assert not session.jobs and window.question_input.text() == "Keep this question"
        with pytest.raises(DelegationError, match="不支持"):
            CompatibleDelegator(saved, "native").run("test", Event())
        for mode in ("public", "off"):
            window.search_mode.setCurrentIndex(window.search_mode.findData(mode))
            assert window.submit_button.isEnabled()
        app.processEvents()
    finally:
        window.close()


def test_floating_panel_can_retry_with_external_search_after_ignored_option(tmp_path, monkeypatch):
    requests = []
    queries = []

    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(body)
            if "web_search_options" in body:
                # A compatible gateway can silently ignore unknown options.
                data = chat("Unverified https://made-up.example") if len(requests) == 1 else chat(
                    "Native answer [1]", annotations=[{"type": "url_citation", "url_citation": LINK}])
            else:
                data = chat(json.dumps({"claims": [
                    {"answer": "Verified answer", "quote": "set required=True", "source_id": "S1"},
                    {"answer": "Invalid answer", "quote": "false quote", "source_id": "S1"},
                ]}))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())

    def retrieve(self, query, *, max_sources, cancel):
        queries.append(query)
        return [RetrievedDocument("S1", "Docs", URL, "", "Please set required=True in Python.")]

    def wait():
        for _ in range(160):
            if session.jobs[-1].status != JobStatus.RUNNING:
                return session.jobs[-1]
            QTest.qWait(20)
        pytest.fail("The background request did not complete")

    monkeypatch.setattr(web_search.PublicWebRetriever, "retrieve", retrieve)
    app = QApplication.instance() or QApplication(["test", "-platform", "offscreen"])
    with ThreadingHTTPServer(("127.0.0.1", 0), Server) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        session = DesktopSession(SQLiteStore(tmp_path / "d.sqlite3"), delegator=CodexDelegator(), condition=Condition.D)
        session.set_goal("private goal", "private next step", "private progress")
        window = MainWindow(session, vision_mode=True)
        panel = VisionPreview(session, window)
        try:
            window.show()
            panel._open_delegation()
            assert not window.search_mode.isVisible()
            service = model_service_config(f"http://127.0.0.1:{server.server_port}/v1", "mock", "")
            assert window._perform(lambda: window.apply_model_service(service, ("delegation",)))
            assert window.search_mode.isVisible() and window.search_mode.currentData() == "off"
            window.search_mode.setCurrentIndex(window.search_mode.findData("native"))
            window.question_input.setText("Use argparse?")
            window.submit_button.click()
            assert wait().status == JobStatus.FAILED
            assert "网页检索" in window.job_status.text() and not queries
            assert "made-up" not in window.job_status.text()
            window.question_input.setText("another draft")
            window.edit_failed_button.click()
            assert window.question_input.text() == "another draft"
            window.question_input.clear()
            window.edit_failed_button.click()
            assert window.question_input.text() == "Use argparse?"
            window.search_mode.setCurrentIndex(window.search_mode.findData("public"))
            assert "DuckDuckGo" in window.delegation_mode_hint.text()
            window.submit_button.click()
            assert window.search_mode.currentData() == "off"
            job = wait()
            assert job.status == JobStatus.READY and job.result.sources == (Source("Docs", URL),)
            assert "网页检索" in window.job_list.currentItem().text()
            assert "模型联网" in window.job_list.item(1).text()
            assert queries == ["Use argparse?"] and URL not in window.job_result.toPlainText()
            window.checkpoint_button.click()
            assert "Verified answer [来源 1]" in window.job_result.toPlainText()
            assert "Invalid answer" not in window.job_result.toPlainText()
            assert window.job_result.document().find("[来源 1]").charFormat().anchorHref() == URL
            window.copy_answer_button.click()
            assert URL in app.clipboard().text()
            window.search_mode.setCurrentIndex(window.search_mode.findData("native"))
            window.question_input.setText("Native?")
            window.submit_button.click()
            window.search_mode.setCurrentIndex(0)
            assert wait().status == JobStatus.READY
            window.reveal_button.click()
            assert "Native answer [来源 1]" in window.job_result.toPlainText()
            assert URL in window.job_result.toPlainText()
            assert len(requests) == 3 and "private" not in json.dumps(requests)
            assert window._perform(lambda: window.apply_model_service(None, ("delegation",)))
            assert not window.search_mode.isVisible()
        finally:
            panel.shutdown()
            window.close()
            server.shutdown()
            thread.join()


@pytest.mark.parametrize("condition,fail", [(Condition.I, False), (Condition.D, False), (Condition.D, True)])
def test_indicator_tracks_background_requests_without_revealing_answers(tmp_path, monkeypatch, condition, fail):
    from intentaware.contracts import DelegationResult

    release = Event()

    def run(*args):
        assert release.wait(4)
        if fail:
            raise DelegationError("No connection")
        return DelegationResult("Private answer\n" * 36, (Source("Docs", URL),))

    monkeypatch.setattr(CompatibleDelegator, "run", run)
    app = QApplication.instance() or QApplication(["test", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "test.db"), delegator=CompatibleDelegator(CONFIG),
                             condition=condition)
    session.set_goal("Test focus", "Review a paper")
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    indicator = panel.indicator
    badge = indicator.request_count
    try:
        window.show()
        window.showMinimized()
        app.processEvents()
        assert indicator.isVisible() and not badge.isVisible()
        panel.auto = True
        indicator.delegation_button.click()
        window.question_input.setText("Private question")
        window.submit_button.click()
        window.question_input.setText("Keep this draft")
        panel.collapse_button.click()
        app.processEvents()
        assert not panel.isVisible() and not panel.pages_docked and panel.auto
        assert indicator.status.text() != "暂停取样"
        assert badge.isVisible() and badge.property("state") == "running"
        release.set()
        for _ in range(100):
            QTest.qWait(20)
            if session.jobs[0].status != JobStatus.RUNNING:
                break
        assert not panel.isVisible() and badge.isVisible()
        assert "Private" not in indicator.delegation_button.toolTip()
        assert badge.text() == ("!" if fail else "1")
        indicator.delegation_button.click()
        app.processEvents()
        assert window.question_input.text() == "Keep this draft"
        if fail:
            assert not badge.isVisible() and window.edit_failed_button.isVisible()
            return
        if condition == Condition.D:
            assert badge.isVisible() and not window.read_answer_button.isVisible()
            assert "Private answer" not in window.job_result.toPlainText()
            window.checkpoint_button.click()
        app.processEvents()
        assert not badge.isVisible()
        before = window.job_result.height()
        window.read_answer_button.click()
        app.processEvents()
        assert not window.request_panel.isVisible() and window.job_result.height() > before
        assert window.answer_heading.text() == "Private question" and CONFIG.model in window.answer_details.text()
        assert window.job_result.document().find(URL).charFormat().anchorHref() == URL
        QTest.keyClick(window.job_result, Qt.Key.Key_Escape)
        app.processEvents()
        assert panel.isVisible() and window.request_panel.isVisible()
        assert window.question_input.text() == "Keep this draft"
        QTest.keyClick(window.question_input, Qt.Key.Key_Escape)
        assert not panel.isVisible() and not panel.pages_docked and panel.auto
    finally:
        release.set()
        panel.shutdown()
        window.close()


def test_indicator_selects_remaining_answer_after_batch_delivery(tmp_path, monkeypatch):
    from intentaware.contracts import DelegationResult

    monkeypatch.setattr(CompatibleDelegator, "run", lambda self, q, cancel: DelegationResult(q + " answered"))
    app = QApplication.instance() or QApplication(["test", "-platform", "offscreen"])
    session = DesktopSession(SQLiteStore(tmp_path / "batch.db"), condition=Condition.D,
                             delegator=CompatibleDelegator(CONFIG))
    session.set_goal("Test", "Review")
    window = MainWindow(session, vision_mode=True)
    panel = VisionPreview(session, window)
    indicator = panel.indicator
    try:
        window.show()
        panel._open_delegation()
        for index, question in enumerate(["First", "Second"]):
            window.search_mode.setCurrentIndex(index)
            window.question_input.setText(question)
            window.submit_button.click()
        panel.collapse_button.click()
        for _ in range(100):
            QTest.qWait(20)
            if all(j.status == JobStatus.READY for j in session.jobs):
                break
        assert indicator.request_count.text() == "2"
        indicator.delegation_button.click()
        window.checkpoint_button.click()
        assert window.job_result.toPlainText() == "Second answered"
        assert indicator.request_count.text() == "1"
        new_config = model_service_config("https://provider.example/v1", "other-model", "")
        window.apply_model_service(new_config, ("delegation",))
        window.read_answer_button.click()
        assert window.answer_details.text() == "模型联网 · test-model"
        panel.collapse_button.click()
        indicator.delegation_button.click()
        app.processEvents()
        assert window.job_result.toPlainText() == "First answered"
        assert not indicator.request_count.isVisible()
        assert window.question_input.isVisible()
    finally:
        panel.shutdown()
        window.close()
