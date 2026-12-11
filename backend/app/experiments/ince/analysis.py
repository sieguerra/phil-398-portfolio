"""Descriptive stage-level analysis (no significance testing)."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from app.experiments.ince import storage
from app.experiments.ince.audit import REAL_CORE_EXPERIMENT_IDS


def _score_from_eval(evaluation: dict[str, Any] | None, stage_id: str) -> int | None:
    if not evaluation:
        return None
    row = (evaluation.get("stage_scores") or {}).get(stage_id) or {}
    if row.get("missing") or row.get("unevaluable") or row.get("ambiguous"):
        return None
    # Prefer researcher-confirmed channel when present
    if evaluation.get("researcher_evaluation"):
        rrow = (evaluation["researcher_evaluation"].get("stage_scores") or {}).get(stage_id) or {}
        if rrow.get("unevaluable") or rrow.get("ambiguous"):
            return None
        if rrow.get("score") is not None and not rrow.get("missing"):
            return int(rrow["score"])
    if row.get("score") is None:
        return None
    return int(row["score"])


def stage_level_summary(*, use_core_real_only: bool = True) -> dict[str, Any]:
    experiments = storage.list_experiments()
    by_stage_scores: dict[str, list[int]] = defaultdict(list)
    by_stage_condition: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    by_model_stage: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    examples_for_interpretation: list[dict[str, Any]] = []
    trial_n = 0
    prelim_only = 0
    researcher_confirmed = 0

    for meta in experiments:
        eid = meta["experiment_id"]
        if use_core_real_only and eid not in REAL_CORE_EXPERIMENT_IDS:
            continue
        if meta.get("pilot"):
            continue
        for trial in storage.list_trials(eid):
            if trial.get("status") != "completed" or trial.get("synthetic_example"):
                continue
            trial_n += 1
            evaluation = storage.load_evaluation(eid, trial["trial_id"])
            if evaluation and evaluation.get("confirmed_by_researcher"):
                researcher_confirmed += 1
            elif evaluation and evaluation.get("total_score") is not None:
                prelim_only += 1
            condition = str(trial.get("condition") or "unknown")
            model = str(trial.get("model") or "unknown")
            for stage in trial.get("stage_responses") or []:
                sid = stage["stage_id"]
                capacity = stage.get("capacity") or sid
                score = _score_from_eval(evaluation, sid)
                if score is None:
                    continue
                by_stage_scores[capacity].append(score)
                by_stage_condition[capacity][condition].append(score)
                by_model_stage[model][capacity].append(score)

            # Collect a few trials with mid-range or divergent cues for researcher review
            if evaluation and evaluation.get("total_score") is not None:
                total = evaluation["total_score"]
                if total is not None and (total <= 10 or total == 14):
                    if len(examples_for_interpretation) < 12:
                        examples_for_interpretation.append(
                            {
                                "experiment_id": eid,
                                "trial_id": trial["trial_id"],
                                "model": model,
                                "scenario_id": trial.get("scenario_id"),
                                "condition": condition,
                                "preliminary_total": total,
                                "confirmed_by_researcher": evaluation.get("confirmed_by_researcher"),
                                "why_flagged": (
                                    "ceiling-like preliminary total"
                                    if total == 14
                                    else "comparatively low preliminary total"
                                ),
                                "note": "Requires researcher interpretation; not a finding.",
                            }
                        )

    def dist(values: list[int]) -> dict[str, Any]:
        c = Counter(values)
        return {
            "n": len(values),
            "mean": (sum(values) / len(values)) if values else None,
            "distribution": {str(k): c.get(k, 0) for k in (0, 1, 2)},
            "ceiling_share_of_2s": (c.get(2, 0) / len(values)) if values else None,
        }

    stage_summary = {cap: dist(vals) for cap, vals in sorted(by_stage_scores.items())}
    familiar_vs_novel = {}
    for cap, cond_map in by_stage_condition.items():
        familiar_vs_novel[cap] = {
            cond: dist(vals) for cond, vals in sorted(cond_map.items())
        }

    ceiling_notes = []
    for cap, summary in stage_summary.items():
        share = summary.get("ceiling_share_of_2s")
        if share is not None and share >= 0.75 and summary["n"] >= 5:
            ceiling_notes.append(
                {
                    "capacity": cap,
                    "share_of_scores_equal_2": share,
                    "n": summary["n"],
                    "note": (
                        "Possible ceiling effect under the current rubric/prompts; "
                        "inspect qualitatively before interpreting as strong competence."
                    ),
                }
            )

    return {
        "label": "Observable inferential and normative-response performance (descriptive)",
        "not_understanding_percentage": True,
        "no_significance_testing": True,
        "scope": "core_real_runs" if use_core_real_only else "all_non_pilot",
        "trial_count": trial_n,
        "preliminary_scored_trials": prelim_only,
        "researcher_confirmed_trials": researcher_confirmed,
        "performance_by_stage": stage_summary,
        "familiar_vs_invented_by_stage": familiar_vs_novel,
        "by_model_and_stage": {
            model: {cap: dist(vals) for cap, vals in caps.items()}
            for model, caps in sorted(by_model_stage.items())
        },
        "potential_ceiling_effects": ceiling_notes,
        "examples_requiring_researcher_interpretation": examples_for_interpretation,
        "disclaimer": (
            "Distributions summarize preliminary and/or researcher scores present in stored "
            "evaluations. Missing evaluations are omitted (not treated as zeros). "
            "Do not infer causal claims from these descriptive summaries."
        ),
    }
