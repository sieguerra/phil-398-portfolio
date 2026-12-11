"""Static Word2Vec baseline trained on text8 via Gensim."""

from __future__ import annotations

import shutil
import ssl
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import certifi
import numpy as np

from app.core.config import settings

W2V_PARAMS = {
    "vector_size": 100,
    "window": 5,
    "min_count": 5,
    "sg": 1,
    "epochs": 5,
    "workers": 1,
    "seed": 42,
}

TEXT8_URL = "http://mattmahoney.net/dc/text8.zip"

_model = None


def w2v_dir() -> Path:
    path = settings.model_cache_dir / "word2vec"
    path.mkdir(parents=True, exist_ok=True)
    return path


def w2v_path() -> Path:
    return w2v_dir() / "text8_word2vec.model"


def text8_path() -> Path:
    return w2v_dir() / "text8"


def word2vec_status() -> dict[str, Any]:
    path = w2v_path()
    return {
        "model": "Word2Vec",
        "corpus": "text8",
        "ready": path.exists(),
        "path": str(path),
        "params": W2V_PARAMS,
        "loaded_in_memory": _model is not None,
        "note": "One static vector per vocabulary word; independent of sentence context.",
        "approx_disk": "~30–50MB model + text8 (~100MB compressed download)",
    }


def _ensure_text8(progress_cb=None) -> Path:
    dest = text8_path()
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    archive = w2v_dir() / "text8.zip"
    if progress_cb:
        progress_cb("Downloading text8 corpus…")
    ctx = ssl.create_default_context(cafile=certifi.where())
    partial = archive.with_suffix(".zip.part")
    with urllib.request.urlopen(TEXT8_URL, context=ctx, timeout=60) as resp, open(partial, "wb") as out:
        shutil.copyfileobj(resp, out, length=1 << 20)
    partial.replace(archive)
    if progress_cb:
        progress_cb("Extracting text8…")
    with zipfile.ZipFile(archive, "r") as zf:
        zf.extract("text8", path=w2v_dir())
    return dest


def prepare_word2vec(progress_cb=None) -> dict[str, Any]:
    """Train (or load) Word2Vec on text8. Explicit action only."""
    global _model
    from gensim.models import Word2Vec
    from gensim.models.word2vec import Text8Corpus

    path = w2v_path()
    if path.exists():
        if progress_cb:
            progress_cb("Loading cached Word2Vec…")
        _model = Word2Vec.load(str(path))
        return word2vec_status() | {"trained_seconds": 0, "cached": True}

    corpus_file = _ensure_text8(progress_cb)
    if progress_cb:
        progress_cb("Training Word2Vec (skip-gram, seed=42)…")
    t0 = time.perf_counter()
    corpus = Text8Corpus(str(corpus_file))
    model = Word2Vec(sentences=corpus, **W2V_PARAMS)
    model.save(str(path))
    _model = model
    elapsed = time.perf_counter() - t0
    meta = w2v_dir() / "meta.txt"
    meta.write_text(
        f"corpus=text8\nsource={TEXT8_URL}\nparams={W2V_PARAMS}\nseconds={elapsed:.2f}\n",
        encoding="utf-8",
    )
    if progress_cb:
        progress_cb(f"Word2Vec trained in {elapsed:.1f}s")
    return word2vec_status() | {"trained_seconds": elapsed, "cached": False}


def _ensure_loaded() -> None:
    global _model
    if _model is not None:
        return
    if not w2v_path().exists():
        raise RuntimeError("Word2Vec is not prepared. Run model preparation first.")
    from gensim.models import Word2Vec

    _model = Word2Vec.load(str(w2v_path()))


def extract_static_vector(target: str) -> tuple[np.ndarray | None, dict[str, Any]]:
    _ensure_loaded()
    assert _model is not None
    key = target.lower()
    if key not in _model.wv:
        return None, {"target": target, "oov": True}
    vec = np.asarray(_model.wv[key], dtype=np.float64)
    return vec, {"target": target, "oov": False, "vector_size": int(vec.shape[0])}
