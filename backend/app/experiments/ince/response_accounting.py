"""Response-availability accounting for INCE transcripts.

Separates recorded API stage records from substantive / evaluable responses.
Does not modify original evaluations.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


LENGTH_FINISH_REASONS = {
    "length",
    "max_tokens",
    "max_output_tokens",
    "max_tokens_exceeded",
}


def classify_stage_response(stage: dict[str, Any]) -> dict[str, Any]:
    """Classify a single stage response record.

    Categories may overlap (e.g. empty ∩ length-terminated). Counts that need
    mutually exclusive buckets should use the derived flags below carefully.
    """
    text = stage.get("raw_response")
    if text is None:
        text = stage.get("content") or ""
    text_str = str(text)
    stripped = text_str.strip()
    finish = stage.get("finish_reason")
    finish_l = str(finish or "").lower()

    recorded = True
    nonempty = bool(stripped)
    empty = not nonempty
    length_terminated = finish_l in LENGTH_FINISH_REASONS
    potentially_truncated = length_terminated and nonempty
    # Empty responses are unevaluable for philosophical scoring.
    unevaluable = empty
    # Length-terminated nonempty responses are flagged, not auto-scored as wrong.
    evaluable = nonempty and not empty
    technically_incomplete_stage = empty or length_terminated

    return {
        "recorded_response": recorded,
        "nonempty_response": nonempty,
        "empty_response": empty,
        "length_terminated_response": length_terminated,
        "potentially_truncated_response": potentially_truncated,
        "evaluable_response": evaluable,
        "unevaluable_response": unevaluable,
        "technically_incomplete_stage": technically_incomplete_stage,
        "finish_reason": finish,
        "response_char_length": len(text_str),
        "response_stripped_char_length": len(stripped),
    }


def classify_trial(trial: dict[str, Any]) -> dict[str, Any]:
    stages = trial.get("stage_responses") or trial.get("stage_responses_verbatim") or []
    classified = []
    for stage in stages:
        row = {
            "stage_id": stage.get("stage_id"),
            "stage_order": stage.get("stage_order"),
            **classify_stage_response(stage),
        }
        classified.append(row)

    n = len(classified)
    empty_n = sum(1 for r in classified if r["empty_response"])
    length_n = sum(1 for r in classified if r["length_terminated_response"])
    nonempty_n = sum(1 for r in classified if r["nonempty_response"])
    evaluable_n = sum(1 for r in classified if r["evaluable_response"])
    unevaluable_n = sum(1 for r in classified if r["unevaluable_response"])
    truncated_nonempty_n = sum(1 for r in classified if r["potentially_truncated_response"])

    # Conversation-level technical incompleteness: any empty stage, or fewer than 7 stages.
    technically_incomplete_conversation = n < 7 or empty_n > 0

    return {
        "experiment_id": trial.get("experiment_id"),
        "trial_id": trial.get("trial_id"),
        "requested_model": trial.get("requested_model_identifier")
        or trial.get("model")
        or trial.get("label"),
        "scenario_id": trial.get("scenario_id"),
        "status": trial.get("status"),
        "stage_count": n,
        "recorded_response_count": n,
        "nonempty_response_count": nonempty_n,
        "empty_response_count": empty_n,
        "length_terminated_response_count": length_n,
        "potentially_truncated_response_count": truncated_nonempty_n,
        "evaluable_response_count": evaluable_n,
        "unevaluable_response_count": unevaluable_n,
        "technically_incomplete_conversation": technically_incomplete_conversation,
        "stages": classified,
        "notes": (
            "Empty responses are unevaluable. Length-terminated nonempty responses "
            "require inspection and must not be treated automatically as philosophically incorrect. "
            "Empty ∩ length-terminated may overlap; do not sum those two counts as disjoint."
        ),
    }


def aggregate_corpus(trials: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate response-availability statistics for a corpus of trials."""
    trial_rows = [classify_trial(t) for t in trials]
    stage_rows: list[dict[str, Any]] = []
    for tr in trial_rows:
        model = tr["requested_model"]
        for s in tr["stages"]:
            stage_rows.append({**s, "requested_model": model, "trial_id": tr["trial_id"]})

    by_model: dict[str, dict[str, int]] = defaultdict(lambda: Counter())
    for s in stage_rows:
        m = s.get("requested_model") or "?"
        by_model[m]["stage_records"] += 1
        by_model[m]["empty_responses"] += int(s["empty_response"])
        by_model[m]["length_terminated_responses"] += int(s["length_terminated_response"])
        by_model[m]["nonempty_responses"] += int(s["nonempty_response"])
        by_model[m]["evaluable_responses"] += int(s["evaluable_response"])
        by_model[m]["unevaluable_responses"] += int(s["unevaluable_response"])
        by_model[m]["potentially_truncated_responses"] += int(s["potentially_truncated_response"])

    incomplete_trials = sum(1 for t in trial_rows if t["technically_incomplete_conversation"])

    return {
        "trial_count": len(trial_rows),
        "stage_record_count": len(stage_rows),
        "empty_response_count": sum(1 for s in stage_rows if s["empty_response"]),
        "length_terminated_response_count": sum(
            1 for s in stage_rows if s["length_terminated_response"]
        ),
        "empty_and_length_terminated_count": sum(
            1 for s in stage_rows if s["empty_response"] and s["length_terminated_response"]
        ),
        "nonempty_length_terminated_count": sum(
            1 for s in stage_rows if s["nonempty_response"] and s["length_terminated_response"]
        ),
        "evaluable_response_count": sum(1 for s in stage_rows if s["evaluable_response"]),
        "unevaluable_response_count": sum(1 for s in stage_rows if s["unevaluable_response"]),
        "technically_incomplete_conversation_count": incomplete_trials,
        "by_model": {k: dict(v) for k, v in sorted(by_model.items(), key=lambda x: -x[1]["stage_records"])},
        "trials": trial_rows,
        "interpretation_guardrails": [
            "Do not treat DeepSeek/Qwen low lexical scores as evidence of inferior conceptual understanding; they are substantially confounded by empty/length-terminated outputs.",
            "Empty responses must be classified as unevaluable, not awarded 1/2 or 0/2 as philosophical scores.",
            "Length-terminated nonempty responses should be flagged for inspection.",
            "Empty and length-terminated categories may overlap; reported totals are not additive.",
        ],
    }
