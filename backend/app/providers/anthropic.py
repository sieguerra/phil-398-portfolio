"""Anthropic Messages API provider."""

from __future__ import annotations

from typing import Any

import httpx

from app.providers.base import BaseChatProvider, ChatMessage, ChatResult, ProviderError


class AnthropicProvider(BaseChatProvider):
    provider_id = "anthropic"
    kind = "anthropic"

    def __init__(self, *, api_key: str, base_url: str = "https://api.anthropic.com"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str,
        temperature: float = 0.2,
        max_tokens: int = 1200,
        **kwargs: Any,
    ) -> ChatResult:
        if not self.api_key:
            raise ProviderError("Anthropic API key is not configured.", retryable=False)
        if not model:
            raise ProviderError("Model identifier is not configured.", retryable=False)

        system_parts = [m.content for m in messages if m.role == "system"]
        chat_messages = [
            {"role": m.role, "content": m.content}
            for m in messages
            if m.role in {"user", "assistant"}
        ]
        if not chat_messages:
            raise ProviderError("No user/assistant messages provided.", retryable=False)

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": chat_messages,
        }
        if system_parts:
            payload["system"] = "\n\n".join(system_parts)

        url = f"{self.base_url}/v1/messages"
        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
                response = await client.post(url, headers=headers, json=payload)
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Anthropic request failed: {exc.__class__.__name__}",
                retryable=True,
                details={"error": str(exc)},
            ) from exc

        if response.status_code >= 400:
            raise ProviderError(
                f"Anthropic returned HTTP {response.status_code}",
                retryable=response.status_code in {408, 429, 500, 502, 503, 504},
                details={"body": response.text[:2000]},
            )

        data = response.json()
        try:
            blocks = data.get("content") or []
            text_parts = [b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
            content = "".join(text_parts)
        except (TypeError, AttributeError) as exc:
            raise ProviderError("Unexpected Anthropic response shape.", details={"raw": data}) from exc

        usage = data.get("usage") or {}
        usage_norm = {
            "prompt_tokens": usage.get("input_tokens"),
            "completion_tokens": usage.get("output_tokens"),
            "total_tokens": (usage.get("input_tokens") or 0) + (usage.get("output_tokens") or 0),
            **usage,
        }
        return ChatResult(
            content=content,
            model=data.get("model") or model,
            provider=self.provider_id,
            raw=data,
            usage=usage_norm,
            finish_reason=data.get("stop_reason"),
            estimated_cost_usd=None,
        )
