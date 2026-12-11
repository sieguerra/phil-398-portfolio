"""Provider contracts for chat completions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ProviderError(Exception):
    """Raised when a provider call fails."""

    def __init__(self, message: str, *, retryable: bool = False, details: dict[str, Any] | None = None):
        super().__init__(message)
        self.retryable = retryable
        self.details = details or {}


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatResult(BaseModel):
    content: str
    model: str
    provider: str
    raw: dict[str, Any] = Field(default_factory=dict)
    usage: dict[str, Any] = Field(default_factory=dict)
    finish_reason: str | None = None
    estimated_cost_usd: float | None = None


class ProviderSpec(BaseModel):
    id: str
    label: str
    kind: str
    requires_api_key: bool = True
    configurable_model: bool = True
    notes: str = ""


class BaseChatProvider(ABC):
    provider_id: str
    kind: str

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str,
        temperature: float = 0.2,
        max_tokens: int = 1200,
        **kwargs: Any,
    ) -> ChatResult:
        raise NotImplementedError

    def estimate_cost(self, usage: dict[str, Any], model: str) -> float | None:
        """Return USD estimate when pricing is known and verified; else None."""
        return None
