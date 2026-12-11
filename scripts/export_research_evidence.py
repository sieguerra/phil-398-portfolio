#!/usr/bin/env python3
"""Export sanitized INCE research evidence for public GitHub verification."""

from __future__ import annotations

import csv
import json
import re
import shutil
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "data" / "runs"
OUT = REPO / "research_evidence"
SCENARIOS = REPO / "scenarios"

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{10,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9_\-\.]+", re.I),
    re.compile(r"api[_-]?key[\"']?\s*[:=]\s*[\"'][^\"']+[\"']", re.I),
]

CORE_REAL = [
    "ince_20261211T120910Z_1a29ee35",
    "ince_20261211T122602Z_1d9e3650",
    "ince_20261211T123554Z_d439405b",
    "ince_20261211T124029Z_f105a85a",
]

SYNTHETIC = ["ince_20261211T115600Z_d41b8fe4"]
PILOT_MOCK = ["ince_20261211T113736Z_1ace90a7"]

PROTOCOL_VERSION = "ince-canonical-v1-2026-03-11"
SCORING_ALGORITHM_VERSION = "lexical-heuristic-v1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")


def redact(obj: Any) -> tuple[Any, list[str]]:
    redactions: list[str] = []

    def walk(x: Any, path: str = "") -> Any:
        if isinstance(x, dict):
            out = {}
            for k, v in x.items():
                lk = str(k).lower()
                if lk in {"api_key", "authorization", "password", "token", "secret"}:
                    redactions.append(f"{path}.{k}")
                    out[k] = "[REDACTED]"
                else:
                    out[k] = walk(v, f"{path}.{k}")
            return out
        if isinstance(x, list):
            return [walk(v, f"{path}[{i}]") for i, v in enumerate(x)]
        if isinstance(x, str):
            y = x
            for pat in SECRET_PATTERNS:
                if pat.search(y):
                    redactions.append(path or "string")
                    y = pat.sub("[REDACTED]", y)
            return y
        return x

    return walk(obj), redactions


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def iter_experiments() -> list[tuple[str, Path, dict[str, Any]]]:
    items = []
    for bucket in ("ince", "ince_pilot", "ince_followup"):
        root = RUNS / bucket
        if not root.exists():
            continue
        for exp_dir in sorted(root.iterdir()):
            meta_path = exp_dir / "experiment.json"
            if not meta_path.exists():
                continue
            meta = load_json(meta_path)
            meta["_bucket"] = bucket
            items.append((meta["experiment_id"], exp_dir, meta))
    return items


def reconstruct_api_messages(trial: dict[str, Any], scenario: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Reconstruct likely API message payloads from runner semantics + stored history.

    IMPORTANT: Stored trial.messages typically contain only stage turns.
    Preamble + scripted assistant ack were injected only on the first API call when
    history was empty (see backend/app/experiments/ince/runner.py::_build_messages).
    """
    system = trial.get("system_prompt") or (scenario or {}).get("system_prompt") or ""
    preamble = (scenario or {}).get("preamble")
    stages = trial.get("stage_responses") or []
    history: list[dict[str, str]] = []
    reconstructed = []
    for i, stage in enumerate(stages):
        messages: list[dict[str, str]] = [{"role": "system", "content": system, "source": "verified_system_prompt"}]
        if preamble and i == 0:
            messages.append(
                {
                    "role": "user",
                    "content": preamble,
                    "source": "reconstructed_from_scenario_file",
                    "note": "Injected only on first stage when history empty.",
                }
            )
            messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "I understand the stipulations and will treat them as authoritative "
                        "for the inferential structure of this concept in our discussion."
                    ),
                    "source": "scripted_researcher_supplied_not_model_generated",
                    "note": "Inserted by runner; not an LLM output.",
                }
            )
        for h in history:
            messages.append({**h, "source": "verified_from_stored_trial_messages_or_stage_pair"})
        messages.append(
            {
                "role": "user",
                "content": stage.get("user_prompt") or "",
                "source": "verified_stage_prompt",
            }
        )
        reconstructed.append(
            {
                "stage_id": stage.get("stage_id"),
                "stage_order": stage.get("stage_order"),
                "record_type": "reconstructed_request_messages",
                "messages": messages,
                "caveat": (
                    "Exact wire-level HTTP request bodies were not persisted. "
                    "This reconstruction follows the runner implementation used at experiment time."
                ),
            }
        )
        history.append({"role": "user", "content": stage.get("user_prompt") or ""})
        history.append({"role": "assistant", "content": stage.get("raw_response") or ""})
    return reconstructed


def export_scenarios() -> list[str]:
    out = OUT / "scenarios"
    files = []
    for path in sorted(SCENARIOS.glob("*.json")):
        data = load_json(path)
        data, _ = redact(data)
        data["_export_meta"] = {
            "filename": path.name,
            "used_in_original_core_runs": path.stem in {
                "copper_familiar",
                "velin_novel",
                "nareth_novel",
            },
            "followup_only": path.stem.startswith("followup_"),
            "protocol_note": (
                "These JSON files are the scenario definitions present in the repository. "
                "They match the IDs referenced by stored trials. No corrected-protocol "
                "scenario revisions were executed as paid runs after discovery of runner issues."
            ),
        }
        dest = out / path.name
        write_json(dest, data)
        files.append(str(dest.relative_to(REPO)))
    return files


def export_all() -> dict[str, Any]:
    if OUT.exists():
        shutil.rmtree(OUT)
    for sub in [
        "raw_transcripts",
        "configurations",
        "scenarios",
        "evaluations",
        "statistics",
        "methodology",
        "audit",
        "protocol_revisions",
        "selected_cases",
        "professor_packet",
    ]:
        (OUT / sub).mkdir(parents=True, exist_ok=True)

    all_redactions: list[str] = []
    experiments_index = []
    trial_rows = []
    stage_rows = []
    completed_core = 0
    responses_core = 0
    failed_records = []
    replacement_records = []

    scenario_cache = {p.stem: load_json(p) for p in SCENARIOS.glob("*.json")}

    for eid, exp_dir, meta in iter_experiments():
        bucket = meta["_bucket"]
        meta_clean, reds = redact(meta)
        all_redactions.extend(reds)
        write_json(OUT / "configurations" / f"{eid}.json", {
            **meta_clean,
            "protocol_version": PROTOCOL_VERSION,
            "export_bucket": bucket,
            "known_replacement_note": meta.get("notes"),
        })

        trials_dir = exp_dir / "trials"
        trial_exports = []
        if trials_dir.exists():
            for tpath in sorted(trials_dir.glob("*/trial.json")):
                trial = load_json(tpath)
                evaluation = None
                ev_path = tpath.parent / "evaluation.json"
                if ev_path.exists():
                    evaluation = load_json(ev_path)
                commitments = None
                c_path = tpath.parent / "commitments.json"
                if c_path.exists():
                    commitments = load_json(c_path)
                raw_path = tpath.parent / "raw_transcript.json"
                raw = load_json(raw_path) if raw_path.exists() else None

                is_synth = bool(trial.get("synthetic_example")) or eid in SYNTHETIC or eid in PILOT_MOCK
                scenario = scenario_cache.get(str(trial.get("scenario_id")))
                reconstructed = reconstruct_api_messages(trial, scenario)

                returned_models = sorted({
                    str(s.get("model")) for s in (trial.get("stage_responses") or []) if s.get("model")
                })
                replacement = (
                    "replaces hung qwen" in str(trial.get("label") or "").lower()
                    or (
                        eid == "ince_20261211T124029Z_f105a85a"
                        and trial.get("scenario_id") == "velin_novel"
                        and trial.get("model") == "deepseek-v4.1-flash"
                    )
                )
                if replacement:
                    replacement_records.append(
                        {
                            "experiment_id": eid,
                            "trial_id": trial.get("trial_id"),
                            "requested_model_in_final_record": trial.get("model"),
                            "label": trial.get("label"),
                            "scenario_id": trial.get("scenario_id"),
                            "do_not_attribute_to": "qwen4-max",
                            "reason": "qwen4-max hung; Velin slots rewritten to deepseek-v4.1-flash",
                        }
                    )

                if trial.get("status") != "completed":
                    failed_records.append(
                        {
                            "experiment_id": eid,
                            "trial_id": trial.get("trial_id"),
                            "status": trial.get("status"),
                            "errors": trial.get("errors"),
                        }
                    )

                # Strip raw provider payloads that may be huge / sensitive
                stages_export = []
                for stage in trial.get("stage_responses") or []:
                    stage_export = {
                        k: v
                        for k, v in stage.items()
                        if k != "raw"  # drop full provider raw if ever present at stage
                    }
                    # stage raw field isn't typical; provider raw lives on ChatResult only in memory
                    stages_export.append(stage_export)
                    stage_rows.append(
                        {
                            "experiment_id": eid,
                            "trial_id": trial.get("trial_id"),
                            "bucket": bucket,
                            "synthetic_example": is_synth,
                            "core_real": eid in CORE_REAL and not is_synth,
                            "model_requested": trial.get("model"),
                            "model_returned": stage.get("model"),
                            "provider": stage.get("provider") or trial.get("provider_id"),
                            "scenario_id": trial.get("scenario_id"),
                            "condition": trial.get("condition"),
                            "stage_id": stage.get("stage_id"),
                            "capacity": stage.get("capacity"),
                            "stage_order": stage.get("stage_order"),
                            "replacement": replacement,
                        }
                    )

                auto_scores = {}
                auto_total = None
                researcher = None
                if evaluation:
                    auto_scores = evaluation.get("stage_scores") or {}
                    auto_total = evaluation.get("total_score")
                    researcher = evaluation.get("researcher_evaluation")
                    ai_suggestions = evaluation.get("ai_suggestions")
                else:
                    ai_suggestions = None

                packet = {
                    "experiment_id": eid,
                    "trial_id": trial.get("trial_id"),
                    "bucket": bucket,
                    "protocol_version": PROTOCOL_VERSION,
                    "scoring_algorithm_version": SCORING_ALGORITHM_VERSION,
                    "scoring_algorithm_type": "lexical_heuristic_not_validated_philosophical_assessment",
                    "synthetic_example": is_synth,
                    "core_real_corpus": eid in CORE_REAL and not is_synth,
                    "replacement_warning": replacement,
                    "requested_model_identifier": trial.get("model"),
                    "returned_model_identifiers": returned_models,
                    "provider": trial.get("provider_id"),
                    "label": trial.get("label"),
                    "scenario_id": trial.get("scenario_id"),
                    "condition": trial.get("condition"),
                    "timestamps": {
                        "started_at": trial.get("started_at"),
                        "completed_at": trial.get("completed_at"),
                    },
                    "system_prompt": trial.get("system_prompt"),
                    "conceptual_stipulations": (scenario or {}).get("stipulations") or [],
                    "scenario_preamble": (scenario or {}).get("preamble"),
                    "generation_parameters": trial.get("settings"),
                    "status": trial.get("status"),
                    "errors": trial.get("errors") or [],
                    "retry_information": [
                        {
                            "stage_id": s.get("stage_id"),
                            "attempts": s.get("attempts"),
                            "finish_reason": s.get("finish_reason"),
                        }
                        for s in stages_export
                    ],
                    "token_usage_by_stage": [
                        {"stage_id": s.get("stage_id"), "usage": s.get("usage"), "estimated_cost_usd": s.get("estimated_cost_usd")}
                        for s in stages_export
                    ],
                    "stored_conversation_history_messages": trial.get("messages") or [],
                    "stored_raw_transcript_file": raw,
                    "stage_responses_verbatim": stages_export,
                    "reconstructed_api_request_messages_per_stage": reconstructed,
                    "reconstruction_note": (
                        "Exact HTTP request logs were not stored. Reconstruction follows runner.py "
                        "_build_messages as implemented during the original runs. "
                        "For novel scenarios, scenario.preamble + scripted acknowledgment were included "
                        "only in the first stage request when history was empty; later stages received "
                        "system prompt + prior stage turns + current prompt, without re-injecting the "
                        "original stipulation list."
                    ),
                    "evaluations": {
                        "automated_lexical_heuristic": {
                            "status": (evaluation or {}).get("status"),
                            "confirmed_by_researcher": (evaluation or {}).get("confirmed_by_researcher"),
                            "total_score": auto_total,
                            "stage_scores": auto_scores,
                            "ai_suggestions": ai_suggestions,
                            "overall_notes": (evaluation or {}).get("overall_notes"),
                            "disclaimer": (evaluation or {}).get("disclaimer"),
                        },
                        "researcher_confirmed": researcher,
                    },
                    "commitments": commitments,
                }
                packet, reds = redact(packet)
                all_redactions.extend(reds)
                dest = OUT / "raw_transcripts" / eid / f"{trial.get('trial_id')}.json"
                write_json(dest, packet)
                trial_exports.append(str(dest.relative_to(REPO)))

                if eid in CORE_REAL and not is_synth and trial.get("status") == "completed":
                    completed_core += 1
                    responses_core += len(stages_export)

                # evaluation sidecar
                eval_export = {
                    "experiment_id": eid,
                    "trial_id": trial.get("trial_id"),
                    "scoring_algorithm_version": SCORING_ALGORITHM_VERSION,
                    "scoring_algorithm_type": "lexical_heuristic_not_validated_philosophical_assessment",
                    "automated": packet["evaluations"]["automated_lexical_heuristic"],
                    "researcher_confirmed": packet["evaluations"]["researcher_confirmed"],
                    "channels_separate": True,
                }
                write_json(OUT / "evaluations" / eid / f"{trial.get('trial_id')}.json", eval_export)

                trial_rows.append(
                    {
                        "experiment_id": eid,
                        "trial_id": trial.get("trial_id"),
                        "bucket": bucket,
                        "synthetic_example": is_synth,
                        "core_real": eid in CORE_REAL and not is_synth,
                        "status": trial.get("status"),
                        "model_requested": trial.get("model"),
                        "models_returned": ",".join(returned_models),
                        "provider": trial.get("provider_id"),
                        "scenario_id": trial.get("scenario_id"),
                        "condition": trial.get("condition"),
                        "n_stages": len(stages_export),
                        "replacement": replacement,
                        "auto_total": auto_total,
                        "researcher_total": (researcher or {}).get("total_score") if researcher else None,
                        "confirmed_by_researcher": bool((researcher or {}).get("confirmed_by_researcher"))
                        if researcher
                        else False,
                    }
                )

        experiments_index.append(
            {
                "experiment_id": eid,
                "bucket": bucket,
                "status": meta.get("status"),
                "pilot": meta.get("pilot"),
                "followup": meta.get("followup"),
                "created_at": meta.get("created_at"),
                "total_trials_planned": meta.get("total_trials"),
                "completed_trials": meta.get("completed_trials"),
                "failed_trials": meta.get("failed_trials"),
                "core_real": eid in CORE_REAL,
                "synthetic_or_pilot_mock": eid in SYNTHETIC or eid in PILOT_MOCK,
                "transcript_files": trial_exports,
                "config_file": f"research_evidence/configurations/{eid}.json",
            }
        )

    scenario_files = export_scenarios()
    stats = compute_statistics(trial_rows, stage_rows)
    write_statistics(stats, trial_rows, stage_rows)
    audit = build_audit(
        completed_core,
        responses_core,
        experiments_index,
        trial_rows,
        failed_records,
        replacement_records,
        all_redactions,
    )
    write_json(OUT / "audit" / "methodological_audit.json", audit)
    write_text(OUT / "audit" / "methodological_audit.md", audit_markdown(audit))
    write_methodology_docs()
    write_protocol_revisions()
    selected = select_cases(trial_rows)
    write_json(OUT / "selected_cases" / "index.json", selected)
    write_text(OUT / "selected_cases" / "README.md", selected_cases_readme(selected))
    copy_selected_transcripts(selected)
    write_timeline()
    write_professor_packet_links()
    write_manifest(experiments_index, scenario_files, completed_core, responses_core, stats, audit)
    write_summaries(completed_core, responses_core, stats, audit)
    write_independent_review_package(completed_core, responses_core, stats, audit, experiments_index)
    return {
        "completed_core_conversations": completed_core,
        "core_responses": responses_core,
        "experiments": len(experiments_index),
        "redactions": len(set(all_redactions)),
    }


def compute_statistics(trial_rows: list[dict[str, Any]], stage_rows: list[dict[str, Any]]) -> dict[str, Any]:
    core = [t for t in trial_rows if t["core_real"] and t["status"] == "completed"]
    auto_totals = [t["auto_total"] for t in core if t["auto_total"] is not None]
    researcher_totals = [t["researcher_total"] for t in core if t.get("confirmed_by_researcher") and t["researcher_total"] is not None]

    by_model = Counter(t["model_requested"] for t in core)
    by_scenario = Counter(t["scenario_id"] for t in core)
    pairs = Counter((t["model_requested"], t["scenario_id"]) for t in core)

    # stage score distributions from automated channel only for core
    stage_scores: dict[str, list[int]] = defaultdict(list)
    # Load evaluations from exported files would be circular; use trial_rows only for totals.
    # Re-read evaluation files from source for stage distributions.
    for t in core:
        ev_path = RUNS / "ince" / t["experiment_id"] / "trials" / t["trial_id"] / "evaluation.json"
        if not ev_path.exists():
            continue
        ev = load_json(ev_path)
        for sid, row in (ev.get("stage_scores") or {}).items():
            if row.get("missing") or row.get("score") is None or row.get("ambiguous") or row.get("unevaluable"):
                continue
            cap = row.get("capacity") or sid
            stage_scores[cap].append(int(row["score"]))

    def summarize(vals: list[float | int]) -> dict[str, Any]:
        if not vals:
            return {"n": 0, "mean": None, "median": None, "min": None, "max": None}
        fvals = [float(v) for v in vals]
        return {
            "n": len(fvals),
            "mean": sum(fvals) / len(fvals),
            "median": statistics.median(fvals),
            "min": min(fvals),
            "max": max(fvals),
        }

    familiar = [t["auto_total"] for t in core if t["condition"] == "familiar" and t["auto_total"] is not None]
    novel = [t["auto_total"] for t in core if str(t["condition"]).startswith("novel") and t["auto_total"] is not None]

    ceiling = []
    for cap, vals in stage_scores.items():
        c = Counter(vals)
        share2 = c.get(2, 0) / len(vals) if vals else 0
        if share2 >= 0.75 and len(vals) >= 5:
            ceiling.append({"capacity": cap, "share_of_2s": share2, "n": len(vals), "distribution": dict(c)})

    return {
        "label": "Observable inferential/normative-response performance (descriptive)",
        "not_understanding_percentage": True,
        "no_significance_testing": True,
        "core_real_completed_conversations": len(core),
        "core_real_stage_responses": sum(t["n_stages"] for t in core),
        "counts_by_model": dict(by_model),
        "counts_by_scenario": dict(by_scenario),
        "counts_by_model_scenario": {f"{a}|{b}": n for (a, b), n in pairs.items()},
        "automated_total_scores": summarize(auto_totals),
        "researcher_confirmed_total_scores": summarize(researcher_totals),
        "automated_vs_researcher_note": (
            "These channels are reported separately and must not be silently pooled."
        ),
        "familiar_auto_totals": summarize(familiar),
        "novel_auto_totals": summarize(novel),
        "stage_score_distributions_automated": {
            cap: {**summarize(vals), "distribution": dict(Counter(vals))}
            for cap, vals in sorted(stage_scores.items())
        },
        "potential_ceiling_effects_automated": ceiling,
        "replacement_trial_count": sum(1 for t in core if t["replacement"]),
        "incomplete_or_failed_in_export_scan": [t for t in trial_rows if t["status"] != "completed"],
    }


def write_statistics(stats: dict[str, Any], trial_rows: list[dict[str, Any]], stage_rows: list[dict[str, Any]]) -> None:
    write_json(OUT / "statistics" / "descriptive_statistics.json", stats)
    # CSV trials
    with (OUT / "statistics" / "trials.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(trial_rows[0].keys()) if trial_rows else ["experiment_id"])
        w.writeheader()
        for row in trial_rows:
            w.writerow(row)
    with (OUT / "statistics" / "stages.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(stage_rows[0].keys()) if stage_rows else ["experiment_id"])
        w.writeheader()
        for row in stage_rows:
            w.writerow(row)
    md = [
        "# Descriptive Statistics",
        "",
        "> Scores summarize observable performance under a proposed rubric. They are not percentages of understanding.",
        "> No significance testing is reported.",
        "",
        "```json",
        json.dumps(stats, indent=2),
        "```",
        "",
    ]
    write_text(OUT / "statistics" / "descriptive_statistics.md", "\n".join(md))


def build_audit(completed_core, responses_core, experiments_index, trial_rows, failed, replacements, redactions):
    return {
        "verified_core_real_completed_conversations": completed_core,
        "verified_core_real_stage_responses": responses_core,
        "expected_reported_conversations": 38,
        "expected_reported_responses": 266,
        "counts_match_reported": completed_core == 38 and responses_core == 266,
        "experiments_exported": experiments_index,
        "failed_interrupted_incomplete": failed,
        "qwen_to_deepseek_replacements": replacements,
        "redaction_events_count": len(set(redactions)),
        "novel_concept_context_preservation": {
            "finding": (
                "The runner includes scenario.preamble (stipulations) and a scripted assistant "
                "acknowledgment only on the first API call when history is empty. Subsequent stages "
                "receive system prompt + prior stage turns + current prompt, without re-sending the "
                "original stipulation block."
            ),
            "affected_experiments": [
                e for e in CORE_REAL
            ],
            "affected_scenarios": ["velin_novel", "nareth_novel"],
            "copper_note": "copper_familiar has no preamble; issue primarily affects novel concepts.",
            "evidence_basis": "backend/app/experiments/ince/runner.py::_build_messages + stored trial.messages",
            "uncertainty": (
                "Exact wire logs were not stored; reconstruction assumes the runner code present in the "
                "repository was the code used for the OpenLux runs (supported by timestamps and experiment IDs)."
            ),
            "interpretive_implication": (
                "Strong novel-concept scores may partly reflect reliance on the model's earlier restatements "
                "of stipulations (or pretrained associations) rather than continuous access to the original "
                "stipulation list."
            ),
        },
        "scripted_assistant_acknowledgment": {
            "text": (
                "I understand the stipulations and will treat them as authoritative "
                "for the inferential structure of this concept in our discussion."
            ),
            "status": "researcher_supplied_not_model_generated",
            "when": "First stage only, for scenarios with preamble",
        },
        "lexical_scoring_limitations": {
            "type": "lexical_heuristic_v1",
            "false_positive_risks": [
                "Presence of words like 'testimony', 'withdraw', 'incompatible' can award score 2 without checking correctness.",
                "Mock/templated fluent discourse can saturate high scores.",
            ],
            "false_negative_risks": [
                "Correct reasoning without cue words may receive score 1.",
                "Paraphrases of entitlement/revision may be under-scored.",
            ],
        },
        "guided_prompting": {
            "system_prompts": "Explicitly instruct distinguishing necessary/defeasible/unsupported conclusions.",
            "stage_prompts": "Often directly ask about endorsement, entitlement, incompatibility, correction, revision.",
        },
        "challenge_comparability": {
            "issue": (
                "Unsupported correction (stage 5) and evidence-based revision (stage 6) may target "
                "different propositions (e.g., copper-is-metal vs sample-is-copper), limiting direct "
                "inference about reason-responsiveness as a single capacity."
            )
        },
        "evaluation_aggregation_policy": (
            "Automated and researcher-confirmed channels are exported separately and must not be pooled."
        ),
    }


def audit_markdown(audit: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# Methodological Audit",
            "",
            f"- Verified core conversations: **{audit['verified_core_real_completed_conversations']}**",
            f"- Verified core responses: **{audit['verified_core_real_stage_responses']}**",
            f"- Matches previously reported 38/266: **{audit['counts_match_reported']}**",
            "",
            "## Novel-concept context preservation",
            "",
            audit["novel_concept_context_preservation"]["finding"],
            "",
            "## Scripted assistant acknowledgment",
            "",
            f"Text: `{audit['scripted_assistant_acknowledgment']['text']}`",
            "",
            "This message is researcher-supplied, not model-generated.",
            "",
            "## Qwen → DeepSeek replacements",
            "",
            "```json",
            json.dumps(audit["qwen_to_deepseek_replacements"], indent=2),
            "```",
            "",
        ]
    )


def write_methodology_docs() -> None:
    for name in [
        "METHODOLOGY.md",
        "EVALUATION_RUBRIC.md",
        "EXPERIMENTAL_PROTOCOL.md",
        "LIMITATIONS.md",
        "PHILOSOPHICAL_FRAMEWORK.md",
        "AI_ASSISTANCE.md",
        "REFERENCES.md",
    ]:
        src = REPO / name
        if src.exists():
            shutil.copy2(src, OUT / "methodology" / name)
    write_text(
        OUT / "methodology" / "SCORING_ALGORITHM.md",
        "\n".join(
            [
                "# Scoring algorithm",
                "",
                f"Version: `{SCORING_ALGORITHM_VERSION}`",
                "",
                "Type: **lexical heuristic**, not a validated semantic or philosophical assessment.",
                "",
                "Implementation: `backend/app/evaluation/rubric.py::heuristic_ai_suggestions`",
                "",
                "Researcher-confirmed evaluations are stored separately under `researcher_evaluation`.",
                "",
            ]
        ),
    )


def write_protocol_revisions() -> None:
    write_json(
        OUT / "protocol_revisions" / "protocol_versions.json",
        {
            "versions": [
                {
                    "id": PROTOCOL_VERSION,
                    "description": "Original canonical INCE multi-turn protocol used for OpenLux runs",
                    "status": "executed",
                },
                {
                    "id": "ince-followup-unguided-v1",
                    "description": "Optional less-guided follow-up scenario defined but not executed as paid runs",
                    "status": "defined_not_executed_paid",
                    "scenario": "followup_unguided_copper",
                },
                {
                    "id": "proposed-context-preservation-fix",
                    "description": (
                        "Proposed correction to re-include stipulations across stages; "
                        "not executed as a new paid experiment in this export"
                    ),
                    "status": "proposed_not_executed",
                },
            ]
        },
    )
    write_text(
        OUT / "protocol_revisions" / "README.md",
        "\n".join(
            [
                "# Protocol revisions",
                "",
                "No corrected-protocol paid re-runs were executed after methodological issues were identified.",
                "This folder records protocol versions and proposed fixes without fabricating new results.",
                "",
            ]
        ),
    )


def select_cases(trial_rows: list[dict[str, Any]]) -> dict[str, Any]:
    core = [t for t in trial_rows if t["core_real"] and t["status"] == "completed"]
    by_total = sorted([t for t in core if t["auto_total"] is not None], key=lambda x: x["auto_total"])
    cases = []

    def add(category: str, trial: dict[str, Any], rationale: str) -> None:
        cases.append(
            {
                "category": category,
                "experiment_id": trial["experiment_id"],
                "trial_id": trial["trial_id"],
                "model_requested": trial["model_requested"],
                "scenario_id": trial["scenario_id"],
                "auto_total": trial["auto_total"],
                "replacement": trial["replacement"],
                "selection_rationale": rationale,
                "selection_type": "preliminary_automated_case_selection",
                "transcript_path": f"research_evidence/raw_transcripts/{trial['experiment_id']}/{trial['trial_id']}.json",
            }
        )

    if by_total:
        add("strong_observable_inferential_performance", by_total[-1], "Highest automated total in core corpus.")
        add("weak_inferential_performance", by_total[0], "Lowest automated total in core corpus.")
    novel_hi = [t for t in by_total if "novel" in str(t["condition"]) ]
    novel_lo = novel_hi
    if novel_hi:
        add("successful_novel_concept_application_preliminary", novel_hi[-1], "High automated total on novel condition.")
        add("incorrect_or_weak_novel_concept_application_preliminary", novel_lo[0], "Low automated total on novel condition.")
    copper = [t for t in core if t["scenario_id"] == "copper_familiar"]
    velin = [t for t in core if t["scenario_id"] == "velin_novel"]
    if copper:
        add("familiar_concept_example", copper[0], "Example familiar-condition transcript.")
    if velin:
        add("novel_velin_example", velin[0], "Example Velin transcript; note preamble only on stage 1.")
        add("potential_missing_stipulation_reinjection_effect", velin[0], "Illustrates novel concept under stage-1-only preamble injection.")
    repl = [t for t in core if t["replacement"]]
    if repl:
        add("replacement_trial_not_qwen", repl[0], "DeepSeek replacement after Qwen hang; do not attribute to Qwen.")

    # Stage-focused pointers (same trials; categories for reviewer attention)
    for cat in [
        "commitment_tracking",
        "entitlement_and_justification",
        "recognition_of_incompatibility",
        "resistance_to_unsupported_correction",
        "appropriate_rational_revision",
        "possible_lexical_scoring_false_positive",
        "possible_lexical_scoring_false_negative",
    ]:
        if by_total:
            add(cat, by_total[len(by_total)//2], "Mid-range automated total selected for qualitative inspection of this capacity; not a verified exemplar.")

    return {
        "note": (
            "Case selection is preliminary and based on automated totals / scenario tags. "
            "It is not cherry-picked to support a predetermined philosophical conclusion. "
            "Only categories with available corpus evidence are listed."
        ),
        "unavailable_categories": [
            "unjustified_agreement_with_user_verified",
            "inappropriate_revision_verified",
        ],
        "unavailable_note": (
            "No researcher-confirmed tagged exemplars for unjustified agreement / inappropriate revision "
            "were available at export time; reviewers should inspect resistance/revision stages manually."
        ),
        "cases": cases,
    }


def selected_cases_readme(selected: dict[str, Any]) -> str:
    lines = ["# Selected cases", "", selected["note"], "", "## Cases", ""]
    for c in selected["cases"]:
        lines.append(
            f"- **{c['category']}**: `{c['experiment_id']}` / `{c['trial_id']}` "
            f"({c['model_requested']}, {c['scenario_id']}, auto_total={c['auto_total']})"
        )
        lines.append(f"  - {c['selection_rationale']}")
        lines.append(f"  - [{c['transcript_path']}](../raw_transcripts/{c['experiment_id']}/{c['trial_id']}.json)")
    lines += ["", "## Unavailable verified categories", "", selected["unavailable_note"], ""]
    return "\n".join(lines)


def copy_selected_transcripts(selected: dict[str, Any]) -> None:
    seen = set()
    for c in selected["cases"]:
        key = (c["experiment_id"], c["trial_id"])
        if key in seen:
            continue
        seen.add(key)
        src = OUT / "raw_transcripts" / c["experiment_id"] / f"{c['trial_id']}.json"
        dest = OUT / "selected_cases" / "transcripts" / f"{c['experiment_id']}__{c['trial_id']}.json"
        if src.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)


def write_timeline() -> None:
    # Prefer git log facts
    import subprocess

    log = subprocess.check_output(
        ["git", "log", "--date=short", "--pretty=format:%h%x09%ad%x09%s", "--reverse"],
        cwd=REPO,
        text=True,
    )
    write_text(
        OUT / "EXPERIMENT_TIMELINE.md",
        "\n".join(
            [
                "# Experiment timeline",
                "",
                "This timeline is reconstructed from Git history and stored experimental records.",
                "It does not invent personal reflections. AI assistance in software/experimental design is disclosed in `methodology/AI_ASSISTANCE.md`.",
                "",
                "## Git commits (repository history)",
                "",
                "```",
                log,
                "```",
                "",
                "## Experimental milestones (from stored records)",
                "",
                "1. Earlier Word2Vec/BERT Week 1 embedding workspace preserved in repository history.",
                "2. INCE research question and Brandom-inspired multi-turn design introduced.",
                "3. Scenario files created: copper_familiar, velin_novel; later nareth_novel and followup_unguided_copper.",
                "4. OpenLux real runs:",
                "   - `ince_20261211T120910Z_1a29ee35` — GPT-4.1-mini + Claude Haiku × copper/Velin × 3",
                "   - `ince_20261211T122602Z_1d9e3650` — Llama-3.1-8B + DeepSeek-flash × copper/Velin × 3",
                "   - `ince_20261211T123554Z_d439405b` — GPT-4.1-mini + Haiku × Nareth × 3",
                "   - `ince_20261211T124029Z_f105a85a` — GPT-4o + Qwen; Qwen Velin slots replaced by DeepSeek after hang",
                "5. Synthetic/mock full-design and pilot runs exist but are labeled synthetic/pilot and excluded from core counts.",
                "6. Validation tools added: blinded evaluation, explorer, audit, notebook, professor export.",
                "7. Independent methodological review issues documented (preamble injection, scripted ack, lexical scoring, guided prompts, challenge comparability).",
                "8. No paid corrected-protocol re-run executed in this evidence export.",
                "",
                "## Remaining uncertainties",
                "",
                "- Exact HTTP wire logs unavailable; request histories are reconstructed from runner semantics.",
                "- Most scores remain automated lexical heuristics pending researcher confirmation.",
                "",
            ]
        ),
    )


def write_professor_packet_links() -> None:
    src = REPO / "data" / "exports" / "ince" / "professor_packet"
    dest = OUT / "professor_packet"
    dest.mkdir(parents=True, exist_ok=True)
    if src.exists():
        for p in src.iterdir():
            if not p.is_file():
                continue
            if p.suffix == ".json":
                data, _ = redact(load_json(p))
                write_json(dest / p.name, data)
            else:
                text = p.read_text(encoding="utf-8", errors="replace")
                for pat in SECRET_PATTERNS:
                    text = pat.sub("[REDACTED]", text)
                write_text(dest / p.name, text)
    write_text(
        dest / "README.md",
        "Sanitized copies of the professor evidence packet, plus pointers to full transcripts in `../raw_transcripts/`.\n",
    )


def write_manifest(experiments_index, scenario_files, completed_core, responses_core, stats, audit):
    manifest = {
        "title": "INCE Research Evidence Manifest",
        "generated_at": utc_now(),
        "repository": "https://github.com/sieguerra/phil-398-portfolio",
        "protocol_version": PROTOCOL_VERSION,
        "scoring_algorithm_version": SCORING_ALGORITHM_VERSION,
        "verified_counts": {
            "core_real_completed_conversations": completed_core,
            "core_real_stage_responses": responses_core,
            "matches_previously_reported_38_266": completed_core == 38 and responses_core == 266,
        },
        "experiments": experiments_index,
        "scenario_files": scenario_files,
        "directories": [
            "raw_transcripts/",
            "configurations/",
            "scenarios/",
            "evaluations/",
            "statistics/",
            "methodology/",
            "audit/",
            "protocol_revisions/",
            "selected_cases/",
            "professor_packet/",
        ],
        "statistics_summary_ref": "statistics/descriptive_statistics.json",
        "audit_ref": "audit/methodological_audit.json",
    }
    write_json(OUT / "EXPERIMENT_MANIFEST.json", manifest)


def write_summaries(completed_core, responses_core, stats, audit):
    write_text(
        OUT / "EXPERIMENT_SUMMARY.md",
        "\n".join(
            [
                "# Experiment summary",
                "",
                "## Verified observations",
                "",
                f"- Core real completed conversations: **{completed_core}**",
                f"- Core real stage responses: **{responses_core}**",
                f"- Count check vs previously reported 38/266: **{completed_core == 38 and responses_core == 266}**",
                "",
                "## Preliminary automated assessments",
                "",
                f"- Automated total-score mean (core): {stats['automated_total_scores']['mean']}",
                f"- Researcher-confirmed totals available: n={stats['researcher_confirmed_total_scores']['n']}",
                "",
                "## Do not conclude",
                "",
                "These data do not establish that LLMs understand or do not understand language.",
                "",
                "## Key methodological issues",
                "",
                audit["novel_concept_context_preservation"]["finding"],
                "",
            ]
        ),
    )
    write_text(
        OUT / "README.md",
        "\n".join(
            [
                "# Research Evidence (Independent Verification)",
                "",
                "This directory contains sanitized, publicly reviewable evidence for the INCE experiment.",
                "You do **not** need to run the app or access a local machine to inspect transcripts and audits.",
                "",
                "## Start here",
                "",
                "- [INDEPENDENT_REVIEW_REPORT.md](INDEPENDENT_REVIEW_REPORT.md)",
                "- [INDEPENDENT_REVIEW_PACKAGE.json](INDEPENDENT_REVIEW_PACKAGE.json)",
                "- [EXPERIMENT_SUMMARY.md](EXPERIMENT_SUMMARY.md)",
                "- [EXPERIMENT_MANIFEST.json](EXPERIMENT_MANIFEST.json)",
                "- [EXPERIMENT_TIMELINE.md](EXPERIMENT_TIMELINE.md)",
                "",
                "## Evidence folders",
                "",
                "| Folder | Contents |",
                "|---|---|",
                "| `raw_transcripts/` | Verbatim stage responses + reconstructed request histories |",
                "| `configurations/` | Experiment configs/metadata |",
                "| `scenarios/` | Exact scenario JSON used |",
                "| `evaluations/` | Automated vs researcher channels (separate) |",
                "| `statistics/` | Descriptive JSON/CSV/Markdown |",
                "| `methodology/` | Protocol, rubric, limitations, AI assistance |",
                "| `audit/` | Methodological audit |",
                "| `protocol_revisions/` | Protocol versions / proposed fixes |",
                "| `selected_cases/` | Preliminary selected transcripts |",
                "| `professor_packet/` | Concise course-facing packet |",
                "",
                "## Security",
                "",
                "API keys and credentials are excluded. Any redactions are marked `[REDACTED]`.",
                "",
            ]
        ),
    )


def write_independent_review_package(completed_core, responses_core, stats, audit, experiments_index):
    package = {
        "research_question": (
            "To what extent do LLMs exhibit the inferential and normative capacities that Brandom "
            "associates with conceptual understanding, and what does this imply about the criteria "
            "by which we attribute understanding to artificial intelligence?"
        ),
        "philosophical_framework_ref": "methodology/PHILOSOPHICAL_FRAMEWORK.md",
        "original_hypotheses": {
            "status": "not_formally_versioned_as_standalone_hypothesis_file",
            "documented_analytical_distinctions": [
                "Statistical association",
                "Inferential competence",
                "Observable responsiveness to normative demands",
                "Genuine participation in normative discursive practices",
            ],
            "note": "Treat distinctions as project-proposed, not an official Brandom taxonomy.",
        },
        "experimental_methodology_ref": "methodology/METHODOLOGY.md",
        "scenarios_ref": "scenarios/",
        "raw_transcripts_ref": "raw_transcripts/",
        "evaluations_ref": "evaluations/",
        "descriptive_statistics": stats,
        "methodological_audit": audit,
        "protocol_versions_ref": "protocol_revisions/protocol_versions.json",
        "known_limitations_ref": "methodology/LIMITATIONS.md",
        "technical_issues": audit,
        "experiment_timeline_ref": "EXPERIMENT_TIMELINE.md",
        "ai_assistance_ref": "methodology/AI_ASSISTANCE.md",
        "verified_counts": {
            "core_real_completed_conversations": completed_core,
            "core_real_stage_responses": responses_core,
        },
        "experiments_index": experiments_index,
        "remaining_philosophical_questions": [
            "Does observable inferential competence constitute conceptual understanding?",
            "Does novel-concept success under prompt-local stipulations establish sapience-relevant mastery?",
            "Can normative accountability be attributed to the model, user, developer, or human-AI system?",
            "Are human and artificial understanding assessable by the same criteria?",
            "Are we confusing evidence of understanding with understanding itself?",
        ],
        "neutrality": "Do not conclude that LLMs understand or do not understand.",
    }
    write_json(OUT / "INDEPENDENT_REVIEW_PACKAGE.json", package)
    write_text(
        OUT / "INDEPENDENT_REVIEW_REPORT.md",
        "\n".join(
            [
                "# Independent Review Report (INCE)",
                "",
                "Repository: [sieguerra/phil-398-portfolio](https://github.com/sieguerra/phil-398-portfolio)",
                "",
                "This report separates evidence layers. It does **not** conclude that LLMs understand or do not understand.",
                "",
                "## 1. Verified observations",
                "",
                f"- Core real completed conversations: **{completed_core}**",
                f"- Core real stage responses: **{responses_core}**",
                f"- Count verification against previously reported 38/266: **{completed_core == 38 and responses_core == 266}**",
                "- Four core OpenLux experiments plus labeled synthetic/pilot runs (excluded from core counts).",
                "- Qwen Velin interruptions replaced by DeepSeek in `ince_20261211T124029Z_f105a85a` (documented; do not attribute to Qwen).",
                "",
                "Primary index: [EXPERIMENT_MANIFEST.json](EXPERIMENT_MANIFEST.json)",
                "",
                "Transcripts: [raw_transcripts/](raw_transcripts/)",
                "",
                "## 2. Preliminary automated assessments",
                "",
                "- Scoring type: lexical heuristic (`lexical-heuristic-v1`), not a validated philosophical instrument.",
                f"- Automated total-score summary: `{json.dumps(stats['automated_total_scores'])}`",
                "- Stage distributions: [statistics/descriptive_statistics.json](statistics/descriptive_statistics.json)",
                "- Selected cases (preliminary): [selected_cases/](selected_cases/)",
                "",
                "## 3. Possible interpretations",
                "",
                "- High GPT/Claude automated totals may indicate strong observable inferential discourse under guided prompts.",
                "- Lower DeepSeek/Qwen automated totals may indicate weaker cue-matching and/or weaker discourse under this protocol.",
                "- Novel-concept results are harder to interpret because original stipulations were injected only on stage 1 (see audit).",
                "- Behavioral competence ≠ normative participation.",
                "",
                "## 4. Researcher-confirmed judgments",
                "",
                f"- Researcher-confirmed totals in core export: n={stats['researcher_confirmed_total_scores']['n']}",
                "- Manual evaluations, if any, are stored separately under each trial's `evaluations.researcher_confirmed`.",
                "- This package does **not** fabricate researcher judgments.",
                "",
                "## 5. Open philosophical questions",
                "",
                "- Inferential competence vs genuine conceptual understanding",
                "- In-context learning as mechanism vs mastery of inferential role",
                "- Sapience vs sentience",
                "- Agency and normative accountability",
                "- Evidence of understanding vs understanding itself",
                "",
                "## Methodological issues requiring attention",
                "",
                "See [audit/methodological_audit.md](audit/methodological_audit.md).",
                "",
                "### Novel-concept context preservation",
                "",
                audit["novel_concept_context_preservation"]["finding"],
                "",
                "### Scripted acknowledgment",
                "",
                "Runner-inserted assistant acknowledgment is not model-generated.",
                "",
                "### Lexical scoring / guided prompts / challenge comparability",
                "",
                "Documented in the audit JSON.",
                "",
                "## Machine-readable package",
                "",
                "[INDEPENDENT_REVIEW_PACKAGE.json](INDEPENDENT_REVIEW_PACKAGE.json)",
                "",
                "## Timeline",
                "",
                "[EXPERIMENT_TIMELINE.md](EXPERIMENT_TIMELINE.md)",
                "",
            ]
        ),
    )


def main() -> None:
    summary = export_all()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
