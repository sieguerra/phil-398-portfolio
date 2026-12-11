import numpy as np

from app.experiments.week1.similarity import (
    analyze_target_word,
    cosine_similarity,
    macro_average_deltas,
    unique_pairs,
)


def test_cosine_orthogonal() -> None:
    a = np.array([1.0, 0.0])
    b = np.array([0.0, 1.0])
    assert abs(cosine_similarity(a, b)) < 1e-9


def test_pair_counts_eight_per_sense() -> None:
    # 8+8 items → 56 within, 64 between
    items = [{"id": f"a{i}", "sense": "s1"} for i in range(8)] + [
        {"id": f"b{i}", "sense": "s2"} for i in range(8)
    ]
    vectors = {it["id"]: np.random.default_rng(0).normal(size=8) for it in items}
    # make within-sense closer
    for i in range(8):
        vectors[f"a{i}"] = np.ones(8) + 0.01 * i
        vectors[f"b{i}"] = -np.ones(8) + 0.01 * i
    out = analyze_target_word(items, vectors)
    assert out["n_within_pairs"] == 56
    assert out["n_between_pairs"] == 64
    assert out["delta"] > 0


def test_unique_pairs_no_reverse_dupes() -> None:
    pairs = unique_pairs(["c", "a", "b"])
    assert pairs == [("a", "b"), ("a", "c"), ("b", "c")]


def test_macro_average() -> None:
    per = {
        "bank": {"delta": 0.3},
        "bat": {"delta": 0.1},
        "crane": {"delta": 0.2},
    }
    assert abs(macro_average_deltas(per) - 0.2) < 1e-9
