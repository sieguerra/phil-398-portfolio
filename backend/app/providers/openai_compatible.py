"""OpenAI-compatible chat provider (OpenAI, many local servers, Gemini OpenAI mode, etc.)."""

from __future__ import annotations

from typing import Any

import httpx

from app.providers.base import BaseChatProvider, ChatMessage, ChatResult, ProviderError

# Only include verified public list prices when known; otherwise return None.
# Values are approximate USD per 1M tokens and must be treated as estimates.
_VERIFIED_PRICE_PER_1M: dict[str, tuple[float, float]] = {
    # (input, output) — verify against provider pricing before relying on estimates
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}


class OpenAICompatibleProvider(BaseChatProvider):
    provider_id = "openai_compatible"
    kind = "openai_compatible"

    def __init__(self, *, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def estimate_cost(self, usage: dict[str, Any], model: str) -> float | None:
        prices = _VERIFIED_PRICE_PER_1M.get(model)
        if not prices:
            return None
        inp, out = prices
        prompt = float(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
        completion = float(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
        return (prompt * inp + completion * out) / 1_000_000.0

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str,
        temperature: float = 0.2,
        max_tokens: int = 1200,
        **kwargs: Any,
    ) -> ChatResult:
        if not self.base_url:
            raise ProviderError("OpenAI-compatible base URL is not configured.", retryable=False)
        if not self.api_key:
            raise ProviderError("API key is not configured.", retryable=False)
        if not model:
            raise ProviderError("Model identifier is not configured.", retryable=False)

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": model,
            "messages": [m.model_dump() for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        # Disable tools/browsing when supported by requesting no tools.
        if kwargs.get("disable_tools", True):
            # Most OpenAI-compatible APIs simply omit tools; do not invent tool configs.
            pass

        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
                response = await client.post(url, headers=headers, json=payload)
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Provider request failed: {exc.__class__.__name__}",
                retryable=True,
                details={"error": str(exc)},
            ) from exc

        if response.status_code >= 400:
            raise ProviderError(
                f"Provider returned HTTP {response.status_code}",
                retryable=response.status_code in {408, 429, 500, 502, 503, 504},
                details={"body": response.text[:2000]},
            )

        data = response.json()
        try:
            choice = data["choices"][0]
            content = choice["message"]["content"] or ""
            finish = choice.get("finish_reason")
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Unexpected provider response shape.", details={"raw": data}) from exc

        usage = data.get("usage") or {}
        return ChatResult(
            content=content,
            model=data.get("model") or model,
            provider=self.provider_id,
            raw=data,
            usage=usage if isinstance(usage, dict) else {},
            finish_reason=finish,
            estimated_cost_usd=self.estimate_cost(usage if isinstance(usage, dict) else {}, model),
        )
