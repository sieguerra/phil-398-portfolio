"""Pairwise cosine similarity, within/between aggregation, and Δ."""

from __future__ import annotations

from itertools import combinations
from typing import Any

import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0.0 or nb == 0.0:
        return float("nan")
    return float(np.dot(a, b) / (na * nb))


def unique_pairs(ids: list[str]) -> list[tuple[str, str]]:
    return list(combinations(sorted(ids), 2))


def classify_pair(
    sense_a: str,
    sense_b: str,
) -> str:
    return "within" if sense_a == sense_b else "between"


def analyze_target_word(
    items: list[dict[str, Any]],
    vectors: dict[str, np.ndarray],
) -> dict[str, Any]:
    """items: {id, sense}; vectors keyed by id."""
    ids = [i["id"] for i in items]
    sense_by_id = {i["id"]: i["sense"] for i in items}
    pairs: list[dict[str, Any]] = []
    within: list[float] = []
    between: list[float] = []

    for a, b in unique_pairs(ids):
        if a not in vectors or b not in vectors:
            continue
        sim = cosine_similarity(vectors[a], vectors[b])
        kind = classify_pair(sense_by_id[a], sense_by_id[b])
        rec = {
            "id_a": a,
            "id_b": b,
            "sense_a": sense_by_id[a],
            "sense_b": sense_by_id[b],
            "kind": kind,
            "cosine": sim,
        }
        pairs.append(rec)
        if kind == "within":
            within.append(sim)
        else:
            between.append(sim)

    mean_within = float(np.mean(within)) if within else float("nan")
    mean_between = float(np.mean(between)) if between else float("nan")
    delta = mean_within - mean_between
    return {
        "n_items": len(items),
        "n_within_pairs": len(within),
        "n_between_pairs": len(between),
        "mean_within": mean_within,
        "mean_between": mean_between,
        "delta": float(delta),
        "pairs": pairs,
    }


def macro_average_deltas(per_word: dict[str, dict[str, Any]]) -> float:
    deltas = [v["delta"] for v in per_word.values()]
    return float(np.mean(deltas)) if deltas else float("nan")
