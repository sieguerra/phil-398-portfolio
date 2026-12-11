"""Experiment 01 job runner — real embeddings only, no fabricated metrics."""

from __future__ import annotations

import json
import threading
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.decomposition import PCA

from app.core.config import settings
from app.experiments.week1 import bert_extract, word2vec_model
from app.experiments.week1.bert_extract import PRIMARY_LAYER
from app.experiments.week1.dataset import included_main
from app.experiments.week1.similarity import analyze_target_word, macro_average_deltas

_lock = threading.Lock()
_jobs: dict[str, dict[str, Any]] = {}


def _runs_dir() -> Path:
    path = settings.runs_dir / "week1"
    path.mkdir(parents=True, exist_ok=True)
    return path


def list_runs() -> list[dict[str, Any]]:
    runs = []
    for path in sorted(_runs_dir().glob("*.json"), reverse=True):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            runs.append(
                {
                    "run_id": data.get("run_id"),
                    "status": data.get("status"),
                    "created_at": data.get("created_at"),
                    "macro_delta_bert": data.get("summary", {}).get("macro_delta_bert"),
                    "macro_delta_word2vec": data.get("summary", {}).get(
                        "macro_delta_word2vec"
                    ),
                    "error": data.get("error"),
                }
            )
        except (OSError, json.JSONDecodeError):
            continue
    # include in-flight
    with _lock:
        for job in _jobs.values():
            if job["status"] in {"queued", "running"}:
                runs.insert(
                    0,
                    {
                        "run_id": job["run_id"],
                        "status": job["status"],
                        "created_at": job.get("created_at"),
                        "progress": job.get("progress"),
                        "message": job.get("message"),
                    },
                )
    return runs


def get_run(run_id: str) -> dict[str, Any] | None:
    with _lock:
        if run_id in _jobs:
            return dict(_jobs[run_id])
    path = _runs_dir() / f"{run_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def get_job_progress(run_id: str) -> dict[str, Any] | None:
    with _lock:
        job = _jobs.get(run_id)
        if job:
            return {
                "run_id": run_id,
                "status": job["status"],
                "progress": job.get("progress", 0),
                "message": job.get("message", ""),
                "error": job.get("error"),
            }
    run = get_run(run_id)
    if not run:
        return None
    return {
        "run_id": run_id,
        "status": run.get("status"),
        "progress": 100 if run.get("status") == "completed" else 0,
        "message": run.get("message", run.get("status")),
        "error": run.get("error"),
    }


def start_experiment(bert_layer: int = PRIMARY_LAYER) -> dict[str, Any]:
    run_id = uuid.uuid4().hex[:12]
    created = datetime.now(timezone.utc).isoformat()
    job = {
        "run_id": run_id,
        "status": "queued",
        "progress": 0,
        "message": "Queued",
        "created_at": created,
        "bert_layer": bert_layer,
        "error": None,
    }
    with _lock:
        _jobs[run_id] = job
    thread = threading.Thread(
        target=_execute,
        args=(run_id, bert_layer),
        daemon=True,
        name=f"week1-run-{run_id}",
    )
    thread.start()
    return {"run_id": run_id, "status": "queued"}


def _update(run_id: str, **kwargs: Any) -> None:
    with _lock:
        if run_id in _jobs:
            _jobs[run_id].update(kwargs)


def _execute(run_id: str, bert_layer: int) -> None:
    try:
        _update(run_id, status="running", progress=5, message="Validating dataset…")
        sentences = included_main()
        if len(sentences) != 48:
            raise RuntimeError(f"Expected 48 main sentences, found {len(sentences)}")

        _update(run_id, progress=10, message="Checking models…")
        if not word2vec_model.word2vec_status()["ready"]:
            raise RuntimeError("Word2Vec not prepared")
        if not bert_extract.bert_status()["ready"]:
            raise RuntimeError("BERT not prepared")

        _update(run_id, progress=15, message="Loading Word2Vec…")
        word2vec_model._ensure_loaded()
        _update(run_id, progress=20, message="Loading BERT…")
        bert_extract._ensure_loaded()

        bert_vectors: dict[str, np.ndarray] = {}
        w2v_vectors: dict[str, np.ndarray] = {}
        metas: dict[str, Any] = {}
        oov: list[str] = []

        n = len(sentences)
        for i, sent in enumerate(sentences):
            pct = 20 + int(55 * (i + 1) / n)
            _update(
                run_id,
                progress=pct,
                message=f"Extracting representations ({i + 1}/{n}): {sent.id}",
            )
            bvec, bmeta = bert_extract.extract_target_vector(
                sent.sentence, sent.target_word, layer=bert_layer
            )
            bert_vectors[sent.id] = bvec
            metas[sent.id] = {
                "bert": bmeta,
                "sentence": sent.sentence,
                "sense": sent.sense,
                "sense_label": sent.sense_label,
                "target_word": sent.target_word,
            }
            wvec, wmeta = word2vec_model.extract_static_vector(sent.target_word)
            metas[sent.id]["word2vec"] = wmeta
            if wvec is None:
                oov.append(sent.id)
            else:
                w2v_vectors[sent.id] = wvec

        _update(run_id, progress=80, message="Computing pairwise similarities…")
        per_word_bert: dict[str, Any] = {}
        per_word_w2v: dict[str, Any] = {}
        for word in ("bank", "bat", "crane"):
            items = [
                {"id": s.id, "sense": s.sense}
                for s in sentences
                if s.target_word == word
            ]
            per_word_bert[word] = analyze_target_word(items, bert_vectors)
            # Word2Vec: all sentences of same word share the same vector → within≈1, between≈1
            # Still compute for transparency as static baseline.
            w_items = [it for it in items if it["id"] in w2v_vectors]
            per_word_w2v[word] = analyze_target_word(w_items, w2v_vectors)

        _update(run_id, progress=90, message="PCA projection…")
        pca_payload = _pca_for_word(sentences, bert_vectors)

        heatmaps = {
            word: _heatmap(per_word_bert[word], sentences, word)
            for word in ("bank", "bat", "crane")
        }

        summary = {
            "macro_delta_bert": macro_average_deltas(per_word_bert),
            "macro_delta_word2vec": macro_average_deltas(per_word_w2v),
            "per_word_bert": {
                w: {
                    "n_within_pairs": per_word_bert[w]["n_within_pairs"],
                    "n_between_pairs": per_word_bert[w]["n_between_pairs"],
                    "mean_within": per_word_bert[w]["mean_within"],
                    "mean_between": per_word_bert[w]["mean_between"],
                    "delta": per_word_bert[w]["delta"],
                }
                for w in per_word_bert
            },
            "per_word_word2vec": {
                w: {
                    "n_within_pairs": per_word_w2v[w]["n_within_pairs"],
                    "n_between_pairs": per_word_w2v[w]["n_between_pairs"],
                    "mean_within": per_word_w2v[w]["mean_within"],
                    "mean_between": per_word_w2v[w]["mean_between"],
                    "delta": per_word_w2v[w]["delta"],
                }
                for w in per_word_w2v
            },
        }

        # Validate expected pair counts (8+8 → C(8,2)*2=56 within, 8*8=64 between)
        for w, block in per_word_bert.items():
            if block["n_within_pairs"] != 56 or block["n_between_pairs"] != 64:
                raise RuntimeError(
                    f"Unexpected pair counts for {w}: "
                    f"within={block['n_within_pairs']} between={block['n_between_pairs']}"
                )

        result = {
            "run_id": run_id,
            "status": "completed",
            "created_at": _jobs[run_id]["created_at"],
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "experiment": "Experiment 01 — Static vs. Contextual Representations",
            "research_question": (
                "Do contextual Transformer representations distinguish different "
                "senses of an ambiguous word more systematically than static word embeddings?"
            ),
            "hypothesis": "Δ = mean within-sense − mean between-sense cosine; expected Δ > 0 for BERT.",
            "models": {
                "bert": bert_extract.BERT_MODEL_ID,
                "bert_layer": bert_layer,
                "word2vec": "gensim Word2Vec text8",
                "word2vec_params": word2vec_model.W2V_PARAMS,
            },
            "dataset_version": "week1-main-v1",
            "n_sentences": 48,
            "limitation": (
                "Word2Vec vs BERT does not isolate the causal effect of contextualization; "
                "models differ in architecture, objective, capacity, and training data. "
                "Positive Δ is not proof of understanding or reference."
            ),
            "oov_sentence_ids": oov,
            "summary": summary,
            "per_word_bert": per_word_bert,
            "per_word_word2vec": per_word_w2v,
            "heatmaps": heatmaps,
            "pca": pca_payload,
            "examples": metas,
            "progress": 100,
            "message": "Completed",
            "error": None,
        }

        # Drop raw huge pair lists duplication: keep pairs inside per_word_*
        path = _runs_dir() / f"{run_id}.json"
        path.write_text(json.dumps(result, default=_json_default, indent=2), encoding="utf-8")
        _update(run_id, status="completed", progress=100, message="Completed", result_path=str(path))
        with _lock:
            _jobs[run_id] = {**_jobs[run_id], **result}
    except Exception as exc:  # noqa: BLE001 — persist failure for UI
        err = f"{exc}\n{traceback.format_exc()}"
        failed = {
            "run_id": run_id,
            "status": "failed",
            "created_at": _jobs.get(run_id, {}).get("created_at"),
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "error": str(exc),
            "traceback": err,
            "progress": _jobs.get(run_id, {}).get("progress", 0),
            "message": "Failed",
        }
        path = _runs_dir() / f"{run_id}.json"
        path.write_text(json.dumps(failed, indent=2), encoding="utf-8")
        _update(run_id, status="failed", message="Failed", error=str(exc))


def _json_default(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    raise TypeError(type(obj))


def _heatmap(
    analysis: dict[str, Any],
    sentences: list,
    word: str,
) -> dict[str, Any]:
    word_sents = [s for s in sentences if s.target_word == word]
    # order by sense then id
    word_sents = sorted(word_sents, key=lambda s: (s.sense, s.id))
    ids = [s.id for s in word_sents]
    labels = [f"{s.id} ({s.sense_label})" for s in word_sents]
    index = {i: n for n, i in enumerate(ids)}
    n = len(ids)
    matrix = [[None if i != j else 1.0 for j in range(n)] for i in range(n)]
    for pair in analysis["pairs"]:
        i = index[pair["id_a"]]
        j = index[pair["id_b"]]
        matrix[i][j] = pair["cosine"]
        matrix[j][i] = pair["cosine"]
    return {"ids": ids, "labels": labels, "matrix": matrix, "word": word}


def _pca_for_word(sentences, bert_vectors: dict[str, np.ndarray]) -> dict[str, Any]:
    out: dict[str, Any] = {"explained_variance_ratio": {}, "points": []}
    all_points = []
    for word in ("bank", "bat", "crane"):
        ids = [s.id for s in sentences if s.target_word == word and s.id in bert_vectors]
        if len(ids) < 2:
            continue
        X = np.stack([bert_vectors[i] for i in ids], axis=0)
        pca = PCA(n_components=2, random_state=42)
        coords = pca.fit_transform(X)
        out["explained_variance_ratio"][word] = pca.explained_variance_ratio_.tolist()
        sense_by_id = {s.id: s for s in sentences}
        for idx, sid in enumerate(ids):
            s = sense_by_id[sid]
            pt = {
                "id": sid,
                "word": word,
                "sense": s.sense,
                "sense_label": s.sense_label,
                "sentence": s.sentence,
                "x": float(coords[idx, 0]),
                "y": float(coords[idx, 1]),
            }
            all_points.append(pt)
    out["points"] = all_points
    out["disclaimer"] = (
        "PCA is a 2D projection that may distort high-dimensional relationships; "
        "it is not a direct picture of semantic meaning or evidence of understanding."
    )
    return out
