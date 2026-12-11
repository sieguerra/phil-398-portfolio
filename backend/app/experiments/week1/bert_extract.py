"""BERT contextual target-word extraction (google-bert/bert-base-uncased)."""

from __future__ import annotations

import os

# The hf-xet transfer backend stalls mid-download on some networks; plain HTTP is reliable.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import re
from typing import Any

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

from app.core.config import settings
from app.core.device import probe_device

BERT_MODEL_ID = "google-bert/bert-base-uncased"
PRIMARY_LAYER = 8  # hidden_states[0]=embeddings; [8]=after 8 Transformer layers

_tokenizer = None
_model = None
_device = None


def bert_cache_dir() -> str:
    path = settings.model_cache_dir / "bert"
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def bert_status() -> dict[str, Any]:
    marker = settings.model_cache_dir / "bert" / ".prepared"
    ready = marker.exists()
    return {
        "model_id": BERT_MODEL_ID,
        "primary_layer": PRIMARY_LAYER,
        "ready": ready,
        "cache_dir": bert_cache_dir(),
        "loaded_in_memory": _model is not None,
        "approx_disk": "~440MB+ for weights",
    }


def prepare_bert(progress_cb=None) -> dict[str, Any]:
    """Explicit download/cache — never called on app boot."""
    if progress_cb:
        progress_cb("Downloading / caching BERT tokenizer and weights…")
    cache = bert_cache_dir()
    tok = AutoTokenizer.from_pretrained(BERT_MODEL_ID, cache_dir=cache, use_fast=True)
    model = AutoModel.from_pretrained(
        BERT_MODEL_ID,
        cache_dir=cache,
        output_hidden_states=True,
    )
    model.eval()
    marker = settings.model_cache_dir / "bert" / ".prepared"
    marker.write_text(BERT_MODEL_ID, encoding="utf-8")
    # Keep references warm for immediate use
    global _tokenizer, _model, _device
    # Prefer CUDA when present. Avoid Apple MPS here: running BERT from a
    # background thread routinely crashes the process with NSException
    # (MPSNDArray unrecognized selector), which looks like "Python quitting".
    if torch.cuda.is_available():
        device = torch.device("cuda")
    else:
        device = torch.device("cpu")
    _device = device
    _tokenizer = tok
    _model = model.to(device)
    if progress_cb:
        progress_cb(f"BERT ready on {device}")
    return bert_status() | {"device": str(device)}


def _ensure_loaded() -> None:
    global _tokenizer, _model, _device
    if _model is not None and _tokenizer is not None:
        return
    if not (settings.model_cache_dir / "bert" / ".prepared").exists():
        raise RuntimeError("BERT is not prepared. Run model preparation first.")
    prepare_bert()


def find_target_char_span(sentence: str, target: str) -> tuple[int, int]:
    pattern = re.compile(rf"\b{re.escape(target)}\b", flags=re.IGNORECASE)
    match = pattern.search(sentence)
    if not match:
        raise ValueError(f"Target '{target}' not found in: {sentence}")
    return match.start(), match.end()


def extract_target_vector(
    sentence: str,
    target: str,
    layer: int = PRIMARY_LAYER,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Mean-pool subword tokens aligned to the target word via char offsets."""
    _ensure_loaded()
    assert _tokenizer is not None and _model is not None and _device is not None

    start, end = find_target_char_span(sentence, target)
    encoding = _tokenizer(
        sentence,
        return_tensors="pt",
        return_offsets_mapping=True,
        add_special_tokens=True,
    )
    offsets = encoding.pop("offset_mapping")[0].tolist()
    input_ids = encoding["input_ids"].to(_device)
    attention_mask = encoding["attention_mask"].to(_device)

    with torch.inference_mode():
        outputs = _model(input_ids=input_ids, attention_mask=attention_mask)
        hidden = outputs.hidden_states[layer][0]  # [seq, hidden]

    token_indices: list[int] = []
    tokens: list[str] = []
    for idx, (off_start, off_end) in enumerate(offsets):
        if off_start == off_end == 0:
            continue  # special tokens
        # overlap with target span
        if off_end > start and off_start < end:
            token_indices.append(idx)
            tokens.append(_tokenizer.convert_ids_to_tokens(int(input_ids[0, idx])))

    if not token_indices:
        raise ValueError(f"No subword tokens aligned for '{target}' in: {sentence}")

    vec = hidden[token_indices].mean(dim=0).detach().cpu().numpy().astype(np.float64)
    meta = {
        "target": target,
        "char_start": start,
        "char_end": end,
        "layer": layer,
        "tokens": tokens,
        "token_indices": token_indices,
        "model_id": BERT_MODEL_ID,
    }
    return vec, meta
