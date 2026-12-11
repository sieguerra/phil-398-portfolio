"""Methodological audit of existing INCE experimental data."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from app.evaluation.rubric import heuristic_ai_suggestions
from app.experiments.ince import storage

# Documented replacement events from the OpenLux expansion run.
KNOWN_REPLACEMENTS = [
    {
        "experiment_id": "ince_20261211T124029Z_f105a85a",
        "original_requested_model": "qwen4-max",
        "replacement_model": "deepseek-v4.1-flash",
        "scenario_id": "velin_novel",
        "reason": (
            "qwen4-max hung mid-trial on Velin; incomplete running trial aborted; "
            "remaining Velin slots rewritten to deepseek-v4.1-flash. "
            "Replacement responses must not be attributed to Qwen."
        ),
        "preserve_original_records": True,
    }
]

REAL_CORE_EXPERIMENT_IDS = [
    "ince_20261211T120910Z_1a29ee35",
    "ince_20261211T122602Z_1d9e3650",
    "ince_20261211T123554Z_d439405b",
    "ince_20261211T124029Z_f105a85a",
]


def _history_ok(trial: dict[str, Any]) -> dict[str, Any]:
    stages = trial.get("stage_responses") or []
    messages = trial.get("messages") or []
    expected_msgs = len(stages) * 2  # user+assistant per stage (preamble aside)
    issues = []
    if trial.get("status") == "completed" and len(stages) != 7:
        issues.append(f"completed trial has {len(stages)} stages, expected 7")
    # Chronology: each stage response should appear in messages
    for i, stage in enumerate(stages):
        prompt = stage.get("user_prompt") or ""
        resp = stage.get("raw_response") or ""
        if prompt and not any(m.get("content") == prompt for m in messages if m.get("role") == "user"):
            issues.append(f"stage {i+1} prompt missing from messages history")
        if resp and not any(m.get("content") == resp for m in messages if m.get("role") == "assistant"):
            issues.append(f"stage {i+1} response missing from messages history")
    return {
        "ok": len(issues) == 0,
        "message_count": len(messages),
        "stage_count": len(stages),
        "expected_min_messages_for_stages": expected_msgs,
        "issues": issues,
    }


def _reproducibility_check(trial: dict[str, Any], evaluation: dict[str, Any] | None) -> dict[str, Any]:
    """Recompute heuristic suggestions and compare to stored AI suggestions if present."""
    recomputed = heuristic_ai_suggestions(trial)
    stored = (evaluation or {}).get("ai_suggestions") or {}
    stored_stages = stored.get("stages") or {}
    mismatches = []
    for sid, row in (recomputed.get("stages") or {}).items():
        prev = stored_stages.get(sid) or {}
        if prev and prev.get("suggested_score") != row.get("suggested_score"):
            mismatches.append(
                {
                    "stage_id": sid,
                    "stored": prev.get("suggested_score"),
                    "recomputed": row.get("suggested_score"),
                }
            )
    # Flag if automated scores were copied into researcher stage_scores without confirmation
    incorrect_auto_as_final = False
    if evaluation and evaluation.get("confirmed_by_researcher") is False:
        if evaluation.get("status") in {"ai_preliminary_only", "evaluated", "partial"}:
            # Preliminary AI scores living in stage_scores is expected but must stay flagged.
            incorrect_auto_as_final = evaluation.get("status") == "evaluated" and not evaluation.get(
                "confirmed_by_researcher"
            )
    return {
        "heuristic_reproducible": len(mismatches) == 0 if stored_stages else None,
        "mismatches": mismatches,
        "confirmed_by_researcher": (evaluation or {}).get("confirmed_by_researcher"),
        "evaluation_status": (evaluation or {}).get("status"),
        "warning_auto_scores_not_researcher_confirmed": (
            (evaluation or {}).get("confirmed_by_researcher") is False
            and (evaluation or {}).get("total_score") is not None
        ),
        "incorrect_auto_as_final_flag": incorrect_auto_as_final,
    }


def audit_corpus(*, include_synthetic: bool = False, include_pilot: bool = False) -> dict[str, Any]:
    experiments = storage.list_experiments()
    selected = []
    for meta in experiments:
        if meta.get("pilot") and not include_pilot:
            continue
        eid = meta["experiment_id"]
        trials = storage.list_trials(eid)
        # Skip pure synthetic mock-only experiments unless requested
        if not include_synthetic and all(t.get("synthetic_example") for t in trials) and trials:
            continue
        selected.append((meta, trials))

    conversation_count = 0
    response_count = 0
    completed = 0
    failed = 0
    running = 0
    by_model: Counter[str] = Counter()
    by_scenario: Counter[str] = Counter()
    history_issues = []
    config_diffs = []
    replacements_found = []
    score_flags = []
    missing_conditions = []
    trial_records = []

    for meta, trials in selected:
        cfg = meta.get("config") or {}
        config_diffs.append(
            {
                "experiment_id": meta["experiment_id"],
                "temperature": cfg.get("temperature"),
                "max_tokens": cfg.get("max_tokens"),
                "variant": cfg.get("variant"),
                "models": cfg.get("models"),
                "scenario_ids": cfg.get("scenario_ids"),
                "trials_per_model_condition": cfg.get("trials_per_model_condition"),
                "notes": meta.get("notes") or cfg.get("notes"),
                "batch_name": meta.get("batch_name"),
            }
        )
        planned = meta.get("planned_trials") or []
        for plan in planned:
            # Detect rewritten labels / replacement attribution
            label = str(plan.get("label") or "")
            if "replaces hung qwen" in label.lower() or "deepseek" in label.lower() and "qwen" in label.lower():
                replacements_found.append(
                    {
                        "experiment_id": meta["experiment_id"],
                        "trial_id": plan.get("trial_id"),
                        "planned_model": plan.get("model"),
                        "label": label,
                        "note": "Do not attribute this trial to Qwen.",
                    }
                )

        for trial in trials:
            conversation_count += 1
            status = trial.get("status")
            if status == "completed":
                completed += 1
            elif status == "failed":
                failed += 1
            elif status == "running":
                running += 1
            stages = trial.get("stage_responses") or []
            response_count += len(stages)
            requested = trial.get("model")
            returned_models = sorted(
                {
                    str(s.get("model"))
                    for s in stages
                    if s.get("model")
                }
            )
            by_model[str(requested)] += 1
            by_scenario[str(trial.get("scenario_id"))] += 1
            hist = _history_ok(trial)
            if not hist["ok"]:
                history_issues.append(
                    {
                        "experiment_id": meta["experiment_id"],
                        "trial_id": trial["trial_id"],
                        **hist,
                    }
                )
            evaluation = storage.load_evaluation(meta["experiment_id"], trial["trial_id"])
            repro = _reproducibility_check(trial, evaluation)
            if repro.get("warning_auto_scores_not_researcher_confirmed"):
                score_flags.append(
                    {
                        "experiment_id": meta["experiment_id"],
                        "trial_id": trial["trial_id"],
                        "issue": "total_score present but confirmed_by_researcher is false",
                        "status": evaluation.get("status") if evaluation else None,
                    }
                )
            # Failed/incomplete incorrectly scored?
            if status != "completed" and evaluation and evaluation.get("total_score") is not None:
                score_flags.append(
                    {
                        "experiment_id": meta["experiment_id"],
                        "trial_id": trial["trial_id"],
                        "issue": "non-completed trial has a total_score",
                        "status": status,
                    }
                )
            if status == "completed" and len(stages) < 7 and evaluation and evaluation.get("total_score") is not None:
                score_flags.append(
                    {
                        "experiment_id": meta["experiment_id"],
                        "trial_id": trial["trial_id"],
                        "issue": "incomplete stage set scored with total",
                        "stage_count": len(stages),
                    }
                )

            trial_records.append(
                {
                    "experiment_id": meta["experiment_id"],
                    "trial_id": trial["trial_id"],
                    "status": status,
                    "requested_model": requested,
                    "returned_models": returned_models,
                    "model_id_match": returned_models == [requested] or (
                        len(returned_models) == 1 and returned_models[0] == requested
                    ),
                    "provider_id": trial.get("provider_id"),
                    "scenario_id": trial.get("scenario_id"),
                    "condition": trial.get("condition"),
                    "synthetic_example": bool(trial.get("synthetic_example")),
                    "errors": trial.get("errors") or [],
                    "settings": trial.get("settings"),
                    "label": trial.get("label"),
                    "replacement_warning": (
                        "replaces hung qwen" in str(trial.get("label") or "").lower()
                        or (
                            requested == "deepseek-v4.1-flash"
                            and meta["experiment_id"] == "ince_20261211T124029Z_f105a85a"
                            and trial.get("scenario_id") == "velin_novel"
                        )
                    ),
                }
            )

    # Missing conditions relative to intended core design
    expected_pairs = {
        ("gpt-4.1-mini-2025-04-14", "copper_familiar"),
        ("gpt-4.1-mini-2025-04-14", "velin_novel"),
        ("claude-haiku-4-5-20251001", "copper_familiar"),
        ("claude-haiku-4-5-20251001", "velin_novel"),
    }
    observed_pairs = {
        (r["requested_model"], r["scenario_id"])
        for r in trial_records
        if r["status"] == "completed" and not r["synthetic_example"]
    }
    for pair in sorted(expected_pairs):
        if pair not in observed_pairs:
            missing_conditions.append({"model": pair[0], "scenario_id": pair[1]})

    core_counts = _count_core_real()

    return {
        "title": "INCE Methodological Audit",
        "disclaimer": (
            "This audit describes corpus integrity. It does not validate understanding. "
            "Automated scores are not researcher-confirmed judgments."
        ),
        "counts": {
            "experiments_included": len(selected),
            "conversations": conversation_count,
            "stage_responses": response_count,
            "completed_trials": completed,
            "failed_trials": failed,
            "running_trials": running,
            "by_requested_model": dict(by_model),
            "by_scenario": dict(by_scenario),
        },
        "core_real_runs_verified": core_counts,
        "known_replacements": KNOWN_REPLACEMENTS,
        "replacements_detected_in_data": replacements_found,
        "configuration_differences": config_diffs,
        "history_preservation_issues": history_issues,
        "scoring_flags": score_flags,
        "missing_conditions_vs_original_design": missing_conditions,
        "trial_records": trial_records,
        "recommendations": [
            "Keep automated and researcher-confirmed evaluations in separate fields.",
            "Do not attribute DeepSeek replacement Velin trials to Qwen.",
            "Use blinded manual evaluation before consulting preliminary AI scores.",
            "Treat totals with confirmed_by_researcher=false as preliminary only.",
        ],
    }


def _count_core_real() -> dict[str, Any]:
    out = {"experiments": [], "conversations": 0, "responses": 0}
    for eid in REAL_CORE_EXPERIMENT_IDS:
        try:
            meta = storage.load_experiment_meta(eid)
        except FileNotFoundError:
            out["experiments"].append({"experiment_id": eid, "present": False})
            continue
        trials = storage.list_trials(eid)
        completed = [t for t in trials if t.get("status") == "completed"]
        responses = sum(len(t.get("stage_responses") or []) for t in completed)
        out["conversations"] += len(completed)
        out["responses"] += responses
        out["experiments"].append(
            {
                "experiment_id": eid,
                "present": True,
                "status": meta.get("status"),
                "completed_trials": len(completed),
                "responses": responses,
                "batch_name": meta.get("batch_name"),
                "notes": (meta.get("notes") or "")[:200],
            }
        )
    return out
