"""Run installed Codex with the current account and a temporary working directory."""

from concurrent.futures import CancelledError
import ctypes
from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Event
from time import monotonic
from typing import TYPE_CHECKING

from intentaware.localization import tr
from intentaware.nlp.errors import NlpTimeoutError, NlpTransportError

if TYPE_CHECKING:
    from intentaware.memory.store import SQLiteStore


CODEX_MODEL_SETTING = "codex_model"
LEGACY_CODEX_MODEL_SETTING = "codex_delegation_model"


@dataclass(frozen=True)
class CodexModel:
    id: str = ""
    supports_images: bool | None = None
    vision_allowed: bool = False

    def save(self, store: "SQLiteStore") -> None:
        store.set_setting(CODEX_MODEL_SETTING, {
            "id": self.id, "supports_images": self.supports_images, "vision_allowed": self.vision_allowed,
        })


def load_codex_model(store: "SQLiteStore") -> CodexModel:
    saved = store.get_setting(CODEX_MODEL_SETTING)
    if isinstance(saved, dict) and isinstance(saved.get("id"), str) and saved["id"].strip():
        images = saved.get("supports_images")
        return CodexModel(saved["id"].strip(), images if isinstance(images, bool) else None,
                          saved.get("vision_allowed") is True)
    legacy = store.get_setting(LEGACY_CODEX_MODEL_SETTING)
    return CodexModel(legacy.strip() if isinstance(legacy, str) else "")


def default_codex_executable() -> str:
    binary = "codex.exe" if sys.platform == "win32" else "codex"
    executable = os.getenv("INTENTAWARE_CODEX_EXE") or shutil.which(binary)
    if executable or sys.platform != "win32":
        return executable or ""
    return _packaged_codex_executable()


def _packaged_codex_executable() -> str:
    """Find the registered Windows desktop package when Explorer's PATH lacks the CLI."""
    pointer = ctypes.POINTER(ctypes.c_uint32)
    kernel = ctypes.WinDLL("kernel32")
    packages = kernel.GetPackagesByPackageFamily
    packages.argtypes = (ctypes.c_wchar_p, pointer, ctypes.POINTER(ctypes.c_wchar_p),
                         pointer, ctypes.c_wchar_p)
    path_for_package = kernel.GetPackagePathByFullName
    path_for_package.argtypes = (ctypes.c_wchar_p, pointer, ctypes.c_wchar_p)
    family = "OpenAI.Codex_2p2nqsd0c76g0"
    count, length = ctypes.c_uint32(), ctypes.c_uint32()
    if packages(family, ctypes.byref(count), None, ctypes.byref(length), None) != 122:
        return ""
    names = (ctypes.c_wchar_p * count.value)()
    buffer = ctypes.create_unicode_buffer(length.value)
    if packages(family, ctypes.byref(count), names, ctypes.byref(length), buffer) != 0:
        return ""
    for name in names:
        length = ctypes.c_uint32()
        if path_for_package(name, ctypes.byref(length), None) != 122:
            continue
        buffer = ctypes.create_unicode_buffer(length.value)
        if path_for_package(name, ctypes.byref(length), buffer) == 0:
            candidate = Path(buffer.value) / "app" / "resources" / "codex.exe"
            if candidate.is_file():
                return str(candidate)
    return ""


def validated_codex_executable(executable: str) -> Path:
    path = Path(executable.strip())
    expected = "codex.exe" if sys.platform == "win32" else "codex"
    if not path.is_absolute() or path.name.lower() != expected or not path.is_file():
        raise ValueError(tr("请选择已安装的 codex.exe。"))
    return path


def find_codex_executable() -> Path:
    try:
        return validated_codex_executable(default_codex_executable())
    except (OSError, ValueError):
        raise NlpTransportError(tr("未找到 Codex。请安装 Codex 并登录后重试。")) from None


def check_codex_login(executable: Path) -> None:
    try:
        subprocess.run(
            [str(executable), "login", "status"], check=True, timeout=10,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.SubprocessError):
        raise NlpTransportError(tr("无法确认 Codex 登录状态。请在 Codex 中登录后重试。")) from None


def codex_command(executable: Path, folder: str, model: str, *, web_search: bool) -> list[str]:
    search = "live" if web_search else "disabled"
    # Each request starts a fresh process, so WebSocket fallback cannot carry over
    # to the next request. Use HTTPS directly for these one-shot requests. Leave
    # the host and credentials to the installed CLI's OpenAI login.
    return [
        str(executable), "exec", "--ignore-user-config", "--ignore-rules",
        "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
        "-c", 'model_provider="ia_https"',
        "-c", 'model_providers.ia_https={name="OpenAI",wire_api="responses",requires_openai_auth=true,supports_websockets=false}',
        "-c", 'approval_policy="never"', "-c", f'web_search="{search}"',
        "--disable", "shell_tool", "--disable", "unified_exec", "--disable", "apps",
        "--disable", "plugins", "--disable", "hooks", "--disable", "memories",
        "--disable", "multi_agent", "--cd", folder, "--model", model,
    ]


def run_codex(command: list[str], folder: str, prompt: str, cancel: Event, timeout: int) -> None:
    deadline = monotonic() + timeout
    if cancel.is_set():
        raise CancelledError()
    try:
        process = subprocess.Popen(
            command, cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, encoding="utf-8",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError:
        raise NlpTransportError(tr("无法启动 Codex，请检查 codex.exe 路径。")) from None
    with process:
        while True:
            if cancel.is_set() or monotonic() >= deadline:
                process.kill()
                process.communicate()
                if cancel.is_set():
                    raise CancelledError()
                raise NlpTimeoutError(tr("Codex 在 {0} 秒内未返回结果。", timeout))
            try:
                process.communicate(prompt, timeout=0.25)
            except subprocess.TimeoutExpired:
                prompt = None
            else:
                break
    if process.returncode != 0:
        raise NlpTransportError(tr("Codex 请求失败。请检查 ChatGPT 登录、模型访问及网络。"))
