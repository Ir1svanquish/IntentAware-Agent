import json
import subprocess
from pathlib import Path

from intentaware.activity.vision_catalog import list_codex_models, list_service_models


def test_codex_catalog_excludes_hidden_and_text_only_models(monkeypatch):
    def run(command, **kwargs):
        assert command[-2:] == ["debug", "models"]
        return subprocess.CompletedProcess(command, 0, json.dumps({"models": [
            {"slug": "vision", "display_name": "Vision", "visibility": "list", "input_modalities": ["image"]},
            {"slug": "hidden", "visibility": "hide", "input_modalities": ["image"]},
            {"slug": "text", "visibility": "list", "input_modalities": ["text"]},
            {"slug": "shared", "visibility": "list", "input_modalities": ["text", "image"]},
        ]}))

    monkeypatch.setattr("intentaware.activity.vision_catalog.subprocess.run", run)
    options = list_codex_models(Path("codex.exe"))
    assert [(option.id, option.name) for option in options] == [("vision", "Vision"), ("shared", "shared")]
    options = list_codex_models(Path("codex.exe"), modality="text")
    assert [(option.id, option.supports_images) for option in options] == [("text", False), ("shared", True)]


def test_compatible_catalog_uses_models_endpoint_and_handles_missing_modalities(monkeypatch):
    from contextlib import closing
    from io import BytesIO

    class Opener:
        def open(self, request, timeout):
            assert request.full_url == "http://127.0.0.1:1234/v1/models"
            assert request.get_method() == "GET"
            assert request.get_header("Authorization") == "Bearer fixture"
            return closing(BytesIO(json.dumps({"data": [
                {"id": "unknown"}, {"id": "text", "input_modalities": ["text"]},
                {"id": "vision", "input_modalities": ["image"]}, {"id": "unknown"},
            ]}).encode("utf-8")))

    monkeypatch.setattr("intentaware.activity.vision_catalog.build_opener", lambda *_: Opener())
    assert [option.id for option in list_service_models("http://127.0.0.1:1234/v1/", "fixture")] == ["unknown", "vision"]
