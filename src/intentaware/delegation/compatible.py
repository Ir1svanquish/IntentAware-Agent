"""Answer a background delegation using the configured Chat Completions service."""

from concurrent.futures import CancelledError
from dataclasses import dataclass
from threading import Event

from intentaware.contracts import DelegationResult
from intentaware.localization import feedback_prompt, tr
from intentaware.nlp.config import LlmConfig
from intentaware.nlp.errors import NlpError
from intentaware.nlp.llm import OpenAICompatibleClient

from .errors import DelegationConfigError, DelegationError
from .web_search import native_search, public_search


SEARCH_UNSUPPORTED = "该模型不支持原生联网，可改用“网页检索”或“普通问答”。"


@dataclass(frozen=True)
class CompatibleDelegator:
    config: LlmConfig
    search: str = "off"

    @property
    def model(self) -> str:
        return self.config.model

    @property
    def search_unavailable(self) -> bool:
        return self.search == "native" and self.config.supports_web_search is False

    @property
    def metadata(self) -> dict:
        return {"model": self.model, "prompt": "compatible-delegation-v1", "search_provider": self.search}

    def run(self, question: str, cancel: Event) -> DelegationResult:
        if cancel.is_set():
            raise CancelledError
        if self.config.requires_key and not self.config.api_key:
            raise DelegationConfigError(tr("请在设置中为此模型服务重新输入 API key。"))
        if self.search_unavailable:
            raise DelegationConfigError(tr(SEARCH_UNSUPPORTED))
        try:
            if self.search == "native":
                return native_search(self.config, question, cancel)
            if self.search == "public":
                return public_search(self.config, question, cancel)
            answer = OpenAICompatibleClient(self.config).complete_text(
                system=feedback_prompt(
                    "Answer the user's delegated question directly. Follow an explicit language request. "
                    "State any important uncertainty and do not claim to have browsed or executed work."
                ),
                user=question,
            )
        except NlpError as error:
            raise DelegationError(str(error)) from None
        if cancel.is_set():
            raise CancelledError
        return DelegationResult(answer.strip())
