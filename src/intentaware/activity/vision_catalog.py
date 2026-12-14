"""Fetch selectable model IDs without starting an analysis request."""

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from intentaware.codex_cli import check_codex_login, find_codex_executable
from intentaware.localization import tr
from intentaware.nlp.errors import NlpResponseError, NlpTransportError

from .vision import vision_endpoint


@dataclass(frozen=True)
class ModelChoice:
    id: str
    name: str
    supports_images: bool | None = False
    supports_web_search: bool | None = None


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # Keep the bearer key on the configured endpoint.


def _rows(raw: str | bytes, key: str) -> list[dict]:
    try:
        data = json.loads(raw)
    except (UnicodeError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get(key), list):
        raise NlpResponseError(tr("服务没有返回可读取的模型列表。"))
    return [item for item in data[key] if isinstance(item, dict)]


def _options(rows: list[dict], id_key: str) -> list[ModelChoice]:
    choices = {}
    for row in rows:
        identifier = row.get(id_key)
        if isinstance(identifier, str) and identifier.strip():
            identifier = identifier.strip()
            name = row.get("display_name")
            name = name if isinstance(name, str) and name else identifier
            modalities = _modalities(row)
            supports_images = "image" in modalities if modalities is not None else None
            choices.setdefault(identifier, ModelChoice(identifier, name, supports_images, _web_search(row)))
    if not choices:
        raise NlpResponseError(tr("没有返回可选模型。"))
    return list(choices.values())


def _web_search(row: dict) -> bool | None:
    # Most compatible /models responses only contain an id. Missing metadata is inconclusive.
    capabilities = row.get("capabilities")
    if isinstance(capabilities, dict):
        tools = capabilities.get("server_tools")
        if isinstance(tools, dict):
            capabilities = tools
        search = capabilities.get("web_search")
        if isinstance(search, dict):
            search = search.get("supported")
        if isinstance(search, bool):
            return search
    value = row.get("supports_web_search")
    return value if isinstance(value, bool) else None


def _modalities(row: dict) -> list | None:
    advertised = row.get("input_modalities")
    architecture = row.get("architecture")
    if not isinstance(advertised, list) and isinstance(architecture, dict):
        advertised = architecture.get("input_modalities")
    return advertised if isinstance(advertised, list) else None


def list_codex_models(executable: Path, *, modality: str = "image") -> list[ModelChoice]:
    try:
        result = subprocess.run(
            [str(executable), "debug", "models"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            encoding="utf-8", check=True, timeout=12,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, UnicodeError, subprocess.SubprocessError):
        raise NlpTransportError(tr("无法读取 Codex 模型。请检查登录状态和 Codex 版本。")) from None
    rows = [row for row in _rows(result.stdout, "models")
            if row.get("visibility") == "list" and isinstance(row.get("input_modalities"), list)
            and modality in row["input_modalities"]]
    return _options(rows, "slug")


def list_codex_delegation_models() -> list[ModelChoice]:
    executable = find_codex_executable()
    check_codex_login(executable)
    return list_codex_models(executable, modality="text")


def list_service_models(base_url: str, api_key: str, *, modality: str = "image") -> list[ModelChoice]:
    address = vision_endpoint(base_url)
    headers = {"Accept": "application/json"}
    if api_key.strip():
        headers["Authorization"] = f"Bearer {api_key.strip()}"
    request = Request(f"{address}/models", headers=headers)
    limit = 1024 * 1024
    try:
        with build_opener(_NoRedirect).open(request, timeout=10) as response:
            raw = response.read(limit + 1)
    except HTTPError as error:
        raise NlpTransportError(tr("读取模型列表失败（HTTP {0}）。", error.code)) from None
    except (OSError, URLError, ValueError):
        raise NlpTransportError(tr("无法连接模型服务。")) from None
    if len(raw) > limit:
        raise NlpResponseError(tr("模型列表超过大小限制。"))
    rows = [row for row in _rows(raw, "data")
            if (modalities := _modalities(row)) is None or modality in modalities]
    return _options(rows, "id")
