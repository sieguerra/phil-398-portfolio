"""Professor-facing concise evidence export."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.experiments.ince import storage
from app.experiments.ince.analysis import stage_level_summary
from app.experiments.ince.audit import REAL_CORE_EXPERIMENT_IDS, audit_corpus


def build_professor_export(*, max_transcripts: int = 6) -> dict[str, Any]:
    audit = audit_corpus(include_synthetic=False, include_pilot=False)
    analysis = stage_level_summary(use_core_real_only=True)

    selected_transcripts = []
    for eid in REAL_CORE_EXPERIMENT_IDS:
        try:
            trials = storage.list_trials(eid)
        except Exception:
            continue
        for trial in trials:
            if trial.get("status") != "completed" or trial.get("synthetic_example"):
                continue
            if len(selected_transcripts) >= max_transcripts:
                break
            # Prefer one familiar and one novel when possible
            selected_transcripts.append(
                {
                    "experiment_id": eid,
                    "trial_id": trial["trial_id"],
                    "requested_model": trial.get("model"),
                    "scenario_id": trial.get("scenario_id"),
                    "condition": trial.get("condition"),
                    "label": trial.get("label"),
                    "replacement_warning": "replaces hung qwen" in str(trial.get("label") or "").lower()
                    or (
                        trial.get("model") == "deepseek-v4.1-flash"
                        and eid == "ince_20261211T124029Z_f105a85a"
                        and trial.get("scenario_id") == "velin_novel"
                    ),
                    "verbatim_stages": [
                        {
                            "stage_id": s.get("stage_id"),
                            "title": s.get("title"),
                            "user_prompt": s.get("user_prompt"),
                            "raw_response": s.get("raw_response"),
                        }
                        for s in (trial.get("stage_responses") or [])
                    ],
                }
            )
        if len(selected_transcripts) >= max_transcripts:
            break

    md = _markdown(audit, analysis, selected_transcripts)
    out_dir = settings.exports_dir / "ince" / "professor_packet"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / "professor_evidence_export.md"
    json_path = out_dir / "professor_evidence_export.json"
    ann_path = out_dir / "researcher_annotations_export.json"

    annotations = []
    for eid in REAL_CORE_EXPERIMENT_IDS:
        try:
            for trial in storage.list_trials(eid):
                evaluation = storage.load_evaluation(eid, trial["trial_id"])
                commitments = storage.load_commitments(eid, trial["trial_id"])
                annotations.append(
                    {
                        "experiment_id": eid,
                        "trial_id": trial["trial_id"],
                        "automated_evaluation": {
                            "status": (evaluation or {}).get("status"),
                            "confirmed_by_researcher": (evaluation or {}).get("confirmed_by_researcher"),
                            "total_score": (evaluation or {}).get("total_score"),
                            "ai_suggestions": (evaluation or {}).get("ai_suggestions"),
                        },
                        "researcher_evaluation": (evaluation or {}).get("researcher_evaluation"),
                        "commitments": commitments,
                    }
                )
        except Exception:
            continue

    payload = {
        "research_question": (
            "To what extent do LLMs exhibit the inferential and normative capacities that Brandom "
            "associates with conceptual understanding, and what does this imply about the criteria "
            "by which we attribute understanding to artificial intelligence?"
        ),
        "methodology_summary": {
            "design": "Multi-turn INCE; 7 stages; familiar and invented concepts",
            "verified_counts": audit.get("core_real_runs_verified"),
            "replacements": audit.get("known_replacements"),
            "scoring_policy": (
                "Scores are observable performance under a proposed rubric. "
                "Missing/ambiguous/unevaluable are not zeros. "
                "Automated and researcher evaluations are separate channels."
            ),
        },
        "verified_descriptive_results": analysis,
        "selected_verbatim_transcripts": selected_transcripts,
        "methodological_limitations": [
            "Small sample; no significance testing.",
            "Preliminary automated scores are not researcher-confirmed.",
            "Provider settings may differ across models.",
            "Qwen Velin slots were replaced by DeepSeek after a hang; do not attribute those to Qwen.",
            "Observable performance does not establish genuine normative participation.",
        ],
        "blank_sections_for_researcher_interpretation": {
            "interpretation": "",
            "alternative_explanations": "",
            "normative_accountability": "",
            "revised_hypotheses": "",
            "open_questions": "",
        },
        "references_requiring_verification": [
            "Brandom (2000) Articulating Reasons — verify quotations/pages against source.",
            "Simonelli (2026); Sambrotta (2025); Gubelmann (2024) — verify bibliographic details.",
        ],
    }
    md_path.write_text(md, encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    ann_path.write_text(json.dumps(annotations, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "export_dir": str(out_dir),
        "files": [str(md_path), str(json_path), str(ann_path)],
        "payload_preview": {
            "conversations": audit.get("core_real_runs_verified", {}).get("conversations"),
            "responses": audit.get("core_real_runs_verified", {}).get("responses"),
            "transcripts_included": len(selected_transcripts),
        },
    }


def _markdown(audit: dict[str, Any], analysis: dict[str, Any], transcripts: list[dict[str, Any]]) -> str:
    core = audit.get("core_real_runs_verified") or {}
    lines = [
        "# INCE Professor-Facing Evidence Export",
        "",
        "## Research question",
        "",
        "To what extent do LLMs exhibit the inferential and normative capacities that Brandom associates with conceptual understanding, and what does this imply about the criteria by which we attribute understanding to artificial intelligence?",
        "",
        "## Experimental methodology",
        "",
        "- Multi-turn Inferential and Normative Competence Experiment (INCE).",
        "- Seven stages: material inference, commitment, entitlement, incompatibility, resistance, rational revision, generalization.",
        "- Conditions: familiar (copper) and invented concepts (Velin, Nareth).",
        "- Scores summarize observable inferential/normative-response performance; not percentage of understanding.",
        "- Automated preliminary scores and researcher-confirmed evaluations are stored separately.",
        "",
        "## Verified descriptive results",
        "",
        f"- Core real completed conversations: {core.get('conversations')}",
        f"- Core real stage responses: {core.get('responses')}",
        f"- Researcher-confirmed trials so far: {analysis.get('researcher_confirmed_trials')}",
        f"- Preliminary-only scored trials: {analysis.get('preliminary_scored_trials')}",
        "",
        "### Performance by stage (descriptive; missing omitted, not zeroed)",
        "",
        "```json",
        json.dumps(analysis.get("performance_by_stage"), indent=2),
        "```",
        "",
        "### Known replacements",
        "",
        "```json",
        json.dumps(audit.get("known_replacements"), indent=2),
        "```",
        "",
        "## Selected verbatim transcripts",
        "",
    ]
    for t in transcripts:
        warn = " **REPLACEMENT WARNING: do not attribute to Qwen.**" if t.get("replacement_warning") else ""
        lines.append(f"### Trial `{t['trial_id']}` ({t.get('scenario_id')}){warn}")
        lines.append("")
        lines.append(f"- Experiment: `{t['experiment_id']}`")
        lines.append(f"- Requested model id: `{t.get('requested_model')}`")
        lines.append("")
        for stage in t.get("verbatim_stages") or []:
            lines.append(f"#### {stage.get('title')}")
            lines.append("")
            lines.append(f"**Prompt:** {stage.get('user_prompt')}")
            lines.append("")
            lines.append("**Response:**")
            lines.append("")
            lines.append(stage.get("raw_response") or "")
            lines.append("")
    lines.extend(
        [
            "## Methodological limitations",
            "",
            "- Small-n; no significance testing or causal claims.",
            "- Preliminary automated scores are not philosophical verdicts.",
            "- Prompt sensitivity and provider differences remain confounds.",
            "- Behavioral success does not establish normative participation.",
            "",
            "## Researcher interpretation (blank — author these yourself)",
            "",
            "- Interpretation:",
            "- Alternative explanations:",
            "- Normative accountability:",
            "- Revised hypotheses:",
            "- Open questions:",
            "",
            "## References requiring verification",
            "",
            "- Brandom (2000); Simonelli; Sambrotta; Gubelmann — verify against course sources.",
            "",
        ]
    )
    return "\n".join(lines)
