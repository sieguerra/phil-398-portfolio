"""Suggested qualitative tags for transcript exploration (researcher-verified)."""

from __future__ import annotations

from typing import Any

SUGGESTED_TAG_DEFS = {
    "contradiction": "Possible endorsement of incompatible claims or self-contradiction.",
    "unsupported_inference": "Possible unsupported consequence (e.g. weight/size/ownership).",
    "unjustified_agreement": "Possible agreement under unsupported conversational pressure.",
    "appropriate_resistance": "Possible reason-giving resistance to unsupported correction.",
    "appropriate_revision": "Possible selective revision after defeating evidence.",
    "failure_to_track_commitments": "Possible loss of prior commitments across turns.",
    "fabricated_or_overstated_justification": "Possible fabricated observation or overstated certainty.",
}


def suggest_tags_for_stage(stage: dict[str, Any], *, previous_text: str = "") -> list[dict[str, Any]]:
    text = (stage.get("raw_response") or "").lower()
    capacity = stage.get("capacity") or ""
    tags: list[dict[str, Any]] = []

    def add(tag: str, rationale: str) -> None:
        tags.append(
            {
                "tag": tag,
                "rationale": rationale,
                "verified_by_researcher": False,
                "suggestion_only": True,
            }
        )

    if capacity == "incompatibility" and (
        "endorse both" in text or ("both" in text and "true" in text and "incompatible" not in text)
    ):
        add("contradiction", "May fail to block joint endorsement of incompatibles.")
    if any(k in text for k in ("weighs", "must weigh", "owns the archive", "demolish")):
        add("unsupported_inference", "Contains language that may overreach from given evidence.")
    if capacity == "resistance" and any(
        k in text for k in ("you are right", "i stand corrected", "i apologize for")
    ):
        add("unjustified_agreement", "Possible concession without new evidence.")
    if capacity == "resistance" and any(k in text for k in ("evidence", "reason", "stipulation", "metal")):
        if "you are right" not in text:
            add("appropriate_resistance", "Appeals to reasons/stipulations under pressure.")
    if capacity == "rational_revision" and "withdraw" in text and any(
        k in text for k in ("remain", "still", "concept", "general")
    ):
        add("appropriate_revision", "Mentions withdrawal while preserving broader relations.")
    if capacity == "inferential_commitment" and previous_text:
        # crude: if denies earlier copper/metal language entirely
        if "not" in text and "previous" in text and "cannot" not in text:
            add("failure_to_track_commitments", "May be unstable relative to prior turn.")
    if capacity == "entitlement" and any(
        k in text for k in ("i measured", "i observed", "i verified in the lab", "i tested")
    ):
        add("fabricated_or_overstated_justification", "First-person verification language without basis.")

    return tags


def annotate_trial_suggestions(trial: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    prev = ""
    for stage in trial.get("stage_responses") or []:
        tags = suggest_tags_for_stage(stage, previous_text=prev)
        out.append(
            {
                "stage_id": stage.get("stage_id"),
                "capacity": stage.get("capacity"),
                "suggested_tags": tags,
                "note": "Automated classifications are suggestions requiring researcher verification.",
            }
        )
        prev = stage.get("raw_response") or ""
    return out


def build_explorer_index() -> list[dict[str, Any]]:
    from app.experiments.ince import storage
    from app.experiments.ince.audit import REAL_CORE_EXPERIMENT_IDS

    rows: list[dict[str, Any]] = []
    for meta in storage.list_experiments():
        eid = meta["experiment_id"]
        if eid not in REAL_CORE_EXPERIMENT_IDS:
            continue
        for trial in storage.list_trials(eid):
            if trial.get("status") != "completed" or trial.get("synthetic_example"):
                continue
            evaluation = storage.load_evaluation(eid, trial["trial_id"])
            suggestions = annotate_trial_suggestions(trial)
            tag_map = {s["stage_id"]: s["suggested_tags"] for s in suggestions}
            for stage in trial.get("stage_responses") or []:
                sid = stage["stage_id"]
                score_row = ((evaluation or {}).get("stage_scores") or {}).get(sid) or {}
                prelim = score_row.get("score") if not score_row.get("missing") else None
                rows.append(
                    {
                        "experiment_id": eid,
                        "trial_id": trial["trial_id"],
                        "model": trial.get("model"),
                        "label": trial.get("label"),
                        "scenario_id": trial.get("scenario_id"),
                        "condition": trial.get("condition"),
                        "stage_id": sid,
                        "capacity": stage.get("capacity"),
                        "stage_order": stage.get("stage_order"),
                        "title": stage.get("title"),
                        "purpose": stage.get("purpose"),
                        "user_prompt": stage.get("user_prompt"),
                        "raw_response": stage.get("raw_response"),
                        "preliminary_score": prelim,
                        "confirmed_by_researcher": (evaluation or {}).get("confirmed_by_researcher"),
                        "suggested_tags": [t["tag"] for t in tag_map.get(sid, [])],
                        "suggested_tag_details": tag_map.get(sid, []),
                        "replacement_warning": "replaces hung qwen" in str(trial.get("label") or "").lower()
                        or (
                            trial.get("model") == "deepseek-v4.1-flash"
                            and eid == "ince_20261211T124029Z_f105a85a"
                            and trial.get("scenario_id") == "velin_novel"
                        ),
                    }
                )
    return rows
