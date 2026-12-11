"""Resolve configured chat providers."""

from __future__ import annotations

import os
from typing import Any

from app.providers.anthropic import AnthropicProvider
from app.providers.base import BaseChatProvider, ProviderSpec
from app.providers.mock import MockChatProvider
from app.providers.openai_compatible import OpenAICompatibleProvider
from app.services import llm_config as llm_config_service

PROVIDER_SPECS: list[ProviderSpec] = [
    ProviderSpec(
        id="mock",
        label="Mock (offline)",
        kind="mock",
        requires_api_key=False,
        notes="Deterministic responses for testing without API cost.",
    ),
    ProviderSpec(
        id="openai_compatible",
        label="OpenAI-compatible",
        kind="openai_compatible",
        notes="OpenAI, local servers, or Gemini OpenAI-compatible endpoints via base URL.",
    ),
    ProviderSpec(
        id="anthropic",
        label="Anthropic",
        kind="anthropic",
        notes="Anthropic Messages API. Set ANTHROPIC_API_KEY or configure in Settings.",
    ),
]


def list_providers() -> list[ProviderSpec]:
    return list(PROVIDER_SPECS)


def _env(*names: str) -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def get_provider(provider_id: str, overrides: dict[str, Any] | None = None) -> BaseChatProvider:
    overrides = overrides or {}
    stored = llm_config_service.get_secret_config()
    multi = llm_config_service.get_multi_provider_config()

    if provider_id == "mock":
        return MockChatProvider()

    if provider_id == "openai_compatible":
        slot = multi.get("openai_compatible") or {}
        base_url = (
            overrides.get("base_url")
            or slot.get("base_url")
            or stored.get("base_url")
            or _env("OPENAI_BASE_URL", "LML_OPENAI_BASE_URL")
            or "https://api.openai.com/v1"
        )
        api_key = (
            overrides.get("api_key")
            or slot.get("api_key")
            or stored.get("api_key")
            or _env("OPENAI_API_KEY", "LML_OPENAI_API_KEY")
        )
        return OpenAICompatibleProvider(base_url=base_url, api_key=api_key)

    if provider_id == "anthropic":
        slot = multi.get("anthropic") or {}
        api_key = (
            overrides.get("api_key")
            or slot.get("api_key")
            or _env("ANTHROPIC_API_KEY", "LML_ANTHROPIC_API_KEY")
        )
        base_url = overrides.get("base_url") or slot.get("base_url") or "https://api.anthropic.com"
        return AnthropicProvider(api_key=api_key, base_url=base_url)

    raise ValueError(f"Unknown provider id: {provider_id}")
