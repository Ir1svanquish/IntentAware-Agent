from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread

from PySide6.QtWidgets import QApplication

from intentaware.activity.vision_catalog import list_service_models
from intentaware.codex_cli import CodexModel
from intentaware.delegation.codex import CodexDelegator
from intentaware.memory.store import SQLiteStore
from intentaware.session import DesktopSession
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow


def test_one_compatible_endpoint_serves_vision_and_delegation(tmp_path):
    from threading import Event

    from PySide6.QtGui import QImage

    from intentaware.activity.vision import assess_image
    from intentaware.model_service import model_service_config
    from intentaware.nlp.llm import OpenAICompatibleClient

    requests = []

    class ModelServer(BaseHTTPRequestHandler):
        def do_GET(self):
            assert self.path == "/v1/models"
            self.reply({"data": [{"id": "text-model", "input_modalities": ["text"]},
                                 {"id": "image-model", "architecture": {"input_modalities": ["text", "image"]}}]})

        def do_POST(self):
            assert self.path == "/v1/chat/completions"
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(payload)
            assert set(payload) == {"model", "messages"}
            message = payload["messages"][-1]["content"]
            reply = "The option can be made required."
            if isinstance(message, list):
                assert message[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")
                reply = '```json\n{"label":"direct_progress","activity":"Editing","evidence":"Editor"}\n```'
            self.reply({"choices": [{"message": {"content": reply}}]})

        def reply(self, data):
            payload = json.dumps(data).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    with ThreadingHTTPServer(("127.0.0.1", 0), ModelServer) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        db = tmp_path / "settings.sqlite3"
        store = SQLiteStore(db)
        session = DesktopSession(store, delegator=CodexDelegator("legacy-model"))
        window = MainWindow(session, vision_mode=True)
        focus = VisionPreview(session, window)
        try:
            base = f"http://127.0.0.1:{server.server_port}/v1"
            options = list_service_models(base, "", modality="text")
            assert [model.id for model in options] == ["text-model", "image-model"]
            assert list_service_models(base, "", modality="image")[0].id == "image-model"
            service = model_service_config(base + "/chat/completions", "image-model", "")
            window.apply_model_service(service, ("delegation", "vision"))
            assert focus.config == service
            assert session.delegator.run("How do I make an argument required?", Event()).answer.startswith("The option")
            image = QImage(12, 12, QImage.Format.Format_RGB32)
            image.fill(0xFFFFFFFF)
            assert assess_image(image, "Goal: write code", OpenAICompatibleClient(focus.config)).activity == "Editing"
            replacement = model_service_config(base, "text-model", "")
            window.apply_model_service(replacement, ("delegation",))
            assert session.delegator.model == "text-model" and focus.config.model == "image-model"
            window._apply_codex_model(CodexModel("new-optional-model"))
            assert session.delegator.model == "text-model"
        finally:
            focus.shutdown()
            window.close()
            server.shutdown()
            thread.join()
        again = DesktopSession(SQLiteStore(db), delegator=CodexDelegator())
        reopened = MainWindow(again, vision_mode=True)
        focus = VisionPreview(again, reopened)
        try:
            assert again.delegator.model == "text-model" and focus.config.model == "image-model"
        finally:
            focus.shutdown()
            reopened.close()
    assert [request["model"] for request in requests] == ["image-model", "image-model"]
