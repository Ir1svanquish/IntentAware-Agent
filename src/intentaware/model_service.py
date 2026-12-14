"""Shared desktop model configuration for screen recognition and delegation."""

from dataclasses import replace
import sys
from urllib.parse import urlsplit

from intentaware.localization import tr
from intentaware.nlp.config import LlmConfig


MODEL_SERVICES = "compatible_model_services"


def model_base_url(value: str) -> str:
    address = value.strip().rstrip("/")
    url = urlsplit(address)
    if (not url.hostname or url.username or url.password or url.query or url.fragment
            or not (url.scheme == "https" or (
                url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
            ))):
        raise ValueError(tr("模型地址需要 HTTPS 或本机 HTTP 地址。"))
    for endpoint in ("/chat/completions", "/models"):
        if url.path.endswith(endpoint):
            return address.removesuffix(endpoint)
    return address


def model_service_config(address: str, model: str, key: str) -> LlmConfig:
    if not model.strip():
        raise ValueError(tr("请输入模型名称。"))
    return LlmConfig(base_url=model_base_url(address), model=model.strip(), api_key=key.strip(),
                     use_json_mode=False, timeout=30, max_retries=0, requires_key=bool(key.strip()))


def load_model_services(store) -> dict[str, LlmConfig]:
    saved = store.get_setting(MODEL_SERVICES, {})
    services = {}
    if not isinstance(saved, dict):
        return services
    for role in ("delegation", "vision"):
        row = saved.get(role)
        if not isinstance(row, dict) or not all(isinstance(row.get(key), str) for key in ("base_url", "model")):
            continue
        try:
            encrypted = row.get("encrypted_key", "")
            key = _protect_windows(bytes.fromhex(encrypted), decrypt=True).decode() if encrypted and sys.platform == "win32" else ""
        except (OSError, ValueError, TypeError):
            key = ""
        try:
            config = model_service_config(row["base_url"], row["model"], key)
        except ValueError:
            continue
        search = row.get("supports_web_search")
        services[role] = replace(config, requires_key=bool(row.get("requires_key")),
                                 supports_web_search=search if isinstance(search, bool) else None)
    return services


def save_model_service(store, config: LlmConfig | None, roles: tuple[str, ...]) -> None:
    saved = store.get_setting(MODEL_SERVICES, {})
    saved = dict(saved) if isinstance(saved, dict) else {}
    if config is None:
        for role in roles:
            saved.pop(role, None)
    else:
        entry = {"base_url": config.base_url, "model": config.model, "requires_key": config.requires_key}
        if config.supports_web_search is not None:
            entry["supports_web_search"] = config.supports_web_search
        if config.api_key and sys.platform == "win32":
            entry["encrypted_key"] = _protect_windows(config.api_key.encode()).hex()
        for role in roles:
            saved[role] = entry
    store.set_setting(MODEL_SERVICES, saved)


def _protect_windows(value: bytes, *, decrypt: bool = False) -> bytes:
    """Use the current Windows user's DPAPI key without putting plaintext in SQLite."""
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("data", ctypes.c_void_p)]

    library = ctypes.WinDLL("crypt32", use_last_error=True)
    function = library.CryptUnprotectData if decrypt else library.CryptProtectData
    function.argtypes = (ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                         ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob))
    function.restype = wintypes.BOOL
    raw = ctypes.create_string_buffer(value)
    source = Blob(len(value), ctypes.addressof(raw))
    result = Blob()
    if not function(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result)):
        raise ctypes.WinError(ctypes.get_last_error())
    free = ctypes.WinDLL("kernel32").LocalFree
    free.argtypes = (ctypes.c_void_p,)
    free.restype = ctypes.c_void_p
    try:
        return ctypes.string_at(result.data, result.length)
    finally:
        free(result.data)
