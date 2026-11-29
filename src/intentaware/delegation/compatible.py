"""Answer a background delegation using the configured Chat Completions service."""

from concurrent.futures import CancelledError
from dataclasses import dataclass
from threading import Event

from intentaware.contracts import DelegationResult
from intentaware.localization import feedback_prompt
from intentaware.nlp.config import LlmConfig
from intentaware.nlp.errors import NlpError
from intentaware.nlp.llm import OpenAICompatibleClient

from .errors import DelegationError


@dataclass(frozen=True)
class CompatibleDelegator:
    config: LlmConfig

    @property
    def model(self) -> str:
        return self.config.model

    @property
    def metadata(self) -> dict:
        return {"model": self.model, "prompt": "compatible-delegation-v1"}

    def run(self, question: str, cancel: Event) -> DelegationResult:
        if cancel.is_set():
            raise CancelledError
        try:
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
