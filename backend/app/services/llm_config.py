"""Persist LLM endpoint settings for experiments.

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


class ProviderSlotUpdate(BaseModel):
    provider_id: str
    base_url: str = ""
    api_key: str = ""
    model: str = ""
    label: str = ""


class ModelSlotPublic(BaseModel):
    provider_id: str
    label: str
    base_url: str
    model: str
    api_key_set: bool
    api_key_preview: str


def _read_raw() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        return {"base_url": "", "api_key": "", "model": "", "providers": {}}
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if "providers" not in data:
            data["providers"] = {}
        return data
    except (OSError, json.JSONDecodeError):
        return {"base_url": "", "api_key": "", "model": "", "providers": {}}


def _write_raw(payload: dict[str, Any]) -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def save_config(update: LlmConfigUpdate) -> LlmConfigPublic:
    existing = _read_raw()
    api_key = update.api_key.strip()
    if not api_key:
        api_key = str(existing.get("api_key") or "")
    payload = {
        **existing,
        "base_url": update.base_url.strip().rstrip("/"),
        "api_key": api_key,
        "model": update.model.strip(),
    }
    # Keep openai_compatible slot in sync with legacy single-config fields.
    providers = dict(payload.get("providers") or {})
    providers["openai_compatible"] = {
        **(providers.get("openai_compatible") or {}),
        "base_url": payload["base_url"],
        "api_key": payload["api_key"],
        "model": payload["model"],
        "label": (providers.get("openai_compatible") or {}).get("label") or "OpenAI-compatible",
    }
    payload["providers"] = providers
    _write_raw(payload)
    return public_config()


def save_provider_slot(update: ProviderSlotUpdate) -> ModelSlotPublic:
    existing = _read_raw()
    providers = dict(existing.get("providers") or {})
    prev = providers.get(update.provider_id) or {}
    api_key = update.api_key.strip() or str(prev.get("api_key") or "")
    slot = {
        "base_url": update.base_url.strip().rstrip("/"),
        "api_key": api_key,
        "model": update.model.strip(),
        "label": update.label.strip() or prev.get("label") or update.provider_id,
    }
    providers[update.provider_id] = slot
    existing["providers"] = providers
    if update.provider_id == "openai_compatible":
        existing["base_url"] = slot["base_url"]
        existing["api_key"] = slot["api_key"]
        existing["model"] = slot["model"]
    _write_raw(existing)
    return _public_slot(update.provider_id, slot)


def get_secret_config() -> dict[str, str]:
    raw = _read_raw()
    return {
        "base_url": str(raw.get("base_url") or "").rstrip("/"),
        "api_key": str(raw.get("api_key") or ""),
        "model": str(raw.get("model") or ""),
    }


def get_multi_provider_config() -> dict[str, dict[str, str]]:
    raw = _read_raw()
    providers = raw.get("providers") or {}
    out: dict[str, dict[str, str]] = {}
    for pid, slot in providers.items():
        if not isinstance(slot, dict):
            continue
        out[str(pid)] = {
            "base_url": str(slot.get("base_url") or "").rstrip("/"),
            "api_key": str(slot.get("api_key") or ""),
            "model": str(slot.get("model") or ""),
            "label": str(slot.get("label") or pid),
        }
    return out


def _preview(key: str) -> str:
    if not key:
        return ""
    return f"••••{key[-4:]}" if len(key) >= 4 else "••••"


def _public_slot(provider_id: str, slot: dict[str, Any]) -> ModelSlotPublic:
    key = str(slot.get("api_key") or "")
    return ModelSlotPublic(
        provider_id=provider_id,
        label=str(slot.get("label") or provider_id),
        base_url=str(slot.get("base_url") or ""),
        model=str(slot.get("model") or ""),
        api_key_set=bool(key),
        api_key_preview=_preview(key),
    )


def public_provider_slots() -> list[ModelSlotPublic]:
    multi = get_multi_provider_config()
    # Ensure defaults appear even if unset.
    for pid, label in (
        ("openai_compatible", "OpenAI-compatible"),
        ("anthropic", "Anthropic"),
        ("mock", "Mock"),
    ):
        multi.setdefault(pid, {"base_url": "", "api_key": "", "model": "", "label": label})
    return [_public_slot(pid, slot) for pid, slot in multi.items()]


def public_config() -> LlmConfigPublic:
    raw = get_secret_config()
    key = raw["api_key"]
    return LlmConfigPublic(
        configured=bool(raw["base_url"] and key),
        base_url=raw["base_url"],
        model=raw["model"],
        api_key_set=bool(key),
        api_key_preview=_preview(key),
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
