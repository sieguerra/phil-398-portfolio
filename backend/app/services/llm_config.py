"""Persist OpenAI-compatible LLM endpoint settings for experiments.

API keys are stored only under data/ (gitignored) and never returned in full
via the API.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from app.core.config import DATA_ROOT

CONFIG_PATH = DATA_ROOT / "llm_config.json"


class LlmConfigUpdate(BaseModel):
    base_url: str = Field(
        description="OpenAI-compatible API base URL, e.g. https://api.openai.com/v1",
    )
    api_key: str = Field(default="", description="Bearer token / API key")
    model: str = Field(
        default="",
        description="Default chat/completions model id for LLM experiments",
    )


class LlmConfigPublic(BaseModel):
    configured: bool
    base_url: str
    model: str
    api_key_set: bool
    api_key_preview: str


def _read_raw() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        return {"base_url": "", "api_key": "", "model": ""}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"base_url": "", "api_key": "", "model": ""}


def save_config(update: LlmConfigUpdate) -> LlmConfigPublic:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    existing = _read_raw()
    api_key = update.api_key.strip()
    # Empty key field keeps the previously stored key.
    if not api_key:
        api_key = str(existing.get("api_key") or "")
    payload = {
        "base_url": update.base_url.strip().rstrip("/"),
        "api_key": api_key,
        "model": update.model.strip(),
    }
    CONFIG_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return public_config()


def get_secret_config() -> dict[str, str]:
    raw = _read_raw()
    return {
        "base_url": str(raw.get("base_url") or "").rstrip("/"),
        "api_key": str(raw.get("api_key") or ""),
        "model": str(raw.get("model") or ""),
    }


def public_config() -> LlmConfigPublic:
    raw = get_secret_config()
    key = raw["api_key"]
    preview = ""
    if key:
        preview = f"••••{key[-4:]}" if len(key) >= 4 else "••••"
    return LlmConfigPublic(
        configured=bool(raw["base_url"] and key),
        base_url=raw["base_url"],
        model=raw["model"],
        api_key_set=bool(key),
        api_key_preview=preview,
    )


async def probe_llm() -> dict[str, Any]:
    """Best-effort connectivity check against an OpenAI-compatible /models endpoint."""
    import httpx

    cfg = get_secret_config()
    if not cfg["base_url"]:
        return {
            "ok": False,
            "status": "not_configured",
            "detail": "Set LLM base URL in Settings.",
        }
    if not cfg["api_key"]:
        return {
            "ok": False,
            "status": "missing_key",
            "detail": "Set LLM API key in Settings.",
        }

    url = f"{cfg['base_url']}/models"
    headers = {"Authorization": f"Bearer {cfg['api_key']}"}
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            response = await client.get(url, headers=headers)
        if response.status_code < 400:
            return {
                "ok": True,
                "status": "reachable",
                "detail": f"Reached {url} ({response.status_code}).",
                "http_status": response.status_code,
                "model": cfg["model"] or None,
            }
        return {
            "ok": False,
            "status": "error",
            "detail": f"{url} returned HTTP {response.status_code}.",
            "http_status": response.status_code,
        }
    except httpx.HTTPError as exc:
        return {
            "ok": False,
            "status": "unreachable",
            "detail": f"Could not reach LLM API: {exc.__class__.__name__}",
        }
