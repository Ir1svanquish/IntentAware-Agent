"""Use an installed, signed-in Codex CLI for one screenshot at a time."""

from concurrent.futures import CancelledError
from dataclasses import dataclass
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event

from PySide6.QtGui import QImage

from intentaware.codex_cli import codex_command, run_codex, validated_codex_executable
from intentaware.localization import tr
from intentaware.nlp.errors import NlpResponseError

from .vision import VISION_INSTRUCTIONS, VISION_SCHEMA, VisualAssessment, image_jpeg, parse_assessment


CODEX_VISION_TIMEOUT = 60


def codex_vision_config(executable: str, model: str) -> "CodexVision":
    path = validated_codex_executable(executable)
    if not model.strip():
        raise ValueError(tr("请输入支持图像输入的模型名。"))
    return CodexVision(path, model.strip())


@dataclass(frozen=True)
class CodexVision:
    executable: Path
    model: str

    def assess(self, image: QImage, prompt: str, cancel: Event) -> VisualAssessment:
        if cancel.is_set():
            raise CancelledError()
        with TemporaryDirectory(prefix="intentaware-codex-") as folder:
            directory = Path(folder)
            screenshot, schema, output = (directory / name for name in ("display.jpg", "schema.json", "result.json"))
            screenshot.write_bytes(image_jpeg(image))
            schema.write_text(json.dumps(VISION_SCHEMA), encoding="utf-8")
            command = codex_command(self.executable, folder, self.model, web_search=False) + [
                "-c", 'model_reasoning_effort="low"',
                "--output-schema", str(schema), "--output-last-message", str(output),
                "--image", str(screenshot), "-",
            ]
            instruction = f"{VISION_INSTRUCTIONS} Use no tools. Return only the requested JSON.\n\n{prompt}"
            run_codex(command, folder, instruction, cancel, CODEX_VISION_TIMEOUT)
            try:
                return parse_assessment(json.loads(output.read_text(encoding="utf-8")))
            except (OSError, UnicodeError, json.JSONDecodeError):
                raise NlpResponseError(tr("Codex 未返回可读的视觉判断。")) from None
