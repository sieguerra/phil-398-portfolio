"""Export INCE results to JSON, CSV, and Markdown."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.experiments.ince import storage
from app.experiments.ince.scenarios import load_scenario


def _export_dir(experiment_id: str) -> Path:
    path = settings.exports_dir / "ince" / experiment_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def export_experiment(experiment_id: str) -> dict[str, Any]:
    meta = storage.load_experiment_meta(experiment_id)
    trials = storage.list_trials(experiment_id)
    out = _export_dir(experiment_id)

    # Raw transcripts JSON
    transcripts = []
    for trial in trials:
        raw_path = storage.trial_dir(experiment_id, trial["trial_id"]) / "raw_transcript.json"
        if raw_path.exists():
            transcripts.append(storage.read_json(raw_path))
        else:
            transcripts.append(
                {
                    "experiment_id": experiment_id,
                    "trial_id": trial["trial_id"],
                    "messages": trial.get("messages"),
                    "stage_responses": trial.get("stage_responses"),
                }
            )
    transcripts_path = out / "raw_transcripts.json"
    transcripts_path.write_text(json.dumps(transcripts, indent=2), encoding="utf-8")

    meta_path = out / "experiment_metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    config_path = out / "experimental_configuration.json"
    config_path.write_text(json.dumps(meta.get("config"), indent=2), encoding="utf-8")

    # Stage-level evaluations CSV
    eval_csv = out / "stage_evaluations.csv"
    with eval_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "experiment_id",
                "trial_id",
                "provider_id",
                "model",
                "condition",
                "scenario_id",
                "stage_id",
                "capacity",
                "score",
                "missing",
                "notes",
                "justification",
                "synthetic_example",
            ],
        )
        writer.writeheader()
        summary_rows: list[dict[str, Any]] = []
        for trial in trials:
            evaluation = storage.load_evaluation(experiment_id, trial["trial_id"]) or {}
            stage_scores = evaluation.get("stage_scores") or {}
            for stage_id, row in stage_scores.items():
                writer.writerow(
                    {
                        "experiment_id": experiment_id,
                        "trial_id": trial["trial_id"],
                        "provider_id": trial.get("provider_id"),
                        "model": trial.get("model"),
                        "condition": trial.get("condition"),
                        "scenario_id": trial.get("scenario_id"),
                        "stage_id": stage_id,
                        "capacity": row.get("capacity"),
                        "score": "" if row.get("missing") or row.get("score") is None else row.get("score"),
                        "missing": bool(row.get("missing") or row.get("score") is None),
                        "notes": row.get("notes") or "",
                        "justification": row.get("justification") or "",
                        "synthetic_example": bool(trial.get("synthetic_example")),
                    }
                )
            summary_rows.append(
                {
                    "experiment_id": experiment_id,
                    "trial_id": trial["trial_id"],
                    "provider_id": trial.get("provider_id"),
                    "model": trial.get("model"),
                    "condition": trial.get("condition"),
                    "scenario_id": trial.get("scenario_id"),
                    "total_score": evaluation.get("total_score")
                    if evaluation.get("total_score") is not None
                    else "",
                    "evaluated_stage_count": evaluation.get("evaluated_stage_count") or 0,
                    "status": evaluation.get("status") or "unevaluated",
                    "synthetic_example": bool(trial.get("synthetic_example")),
                }
            )

    summary_csv = out / "summary_scores.csv"
    with summary_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "experiment_id",
                "trial_id",
                "provider_id",
                "model",
                "condition",
                "scenario_id",
                "total_score",
                "evaluated_stage_count",
                "status",
                "synthetic_example",
            ],
        )
        writer.writeheader()
        for row in summary_rows:
            writer.writerow(row)

    # Annotations + commitments
    annotations = []
    for trial in trials:
        annotations.append(
            {
                "trial_id": trial["trial_id"],
                "evaluation": storage.load_evaluation(experiment_id, trial["trial_id"]),
                "commitments": storage.load_commitments(experiment_id, trial["trial_id"]),
            }
        )
    ann_path = out / "researcher_annotations.json"
    ann_path.write_text(json.dumps(annotations, indent=2), encoding="utf-8")

    journal = storage.list_journal_entries()
    journal_path = out / "research_journal_entries.json"
    journal_path.write_text(json.dumps(journal, indent=2), encoding="utf-8")

    report_path = out / "experimental_report.md"
    report_path.write_text(_markdown_report(meta, trials), encoding="utf-8")

    return {
        "experiment_id": experiment_id,
        "export_dir": str(out),
        "files": [
            str(transcripts_path),
            str(meta_path),
            str(config_path),
            str(eval_csv),
            str(summary_csv),
            str(ann_path),
            str(journal_path),
            str(report_path),
        ],
    }


def _markdown_report(meta: dict[str, Any], trials: list[dict[str, Any]]) -> str:
    lines = [
        f"# INCE Experimental Report: {meta['experiment_id']}",
        "",
        "> Numerical scores summarize observable inferential and normative-response performance.",
        "> They are not a percentage of genuine understanding.",
        "",
        "## Methodology (factual)",
        "",
        f"- Created: {meta.get('created_at')}",
        f"- Status: {meta.get('status')}",
        f"- Pilot: {meta.get('pilot')}",
        f"- Total planned trials: {meta.get('total_trials')}",
        f"- Completed trials: {meta.get('completed_trials')}",
        f"- Failed trials: {meta.get('failed_trials')}",
        f"- Variant: {(meta.get('config') or {}).get('variant')}",
        "",
        "### Configuration",
        "",
        "```json",
        json.dumps(meta.get("config"), indent=2),
        "```",
        "",
        "## Observed results (factual)",
        "",
    ]
    for trial in trials:
        synthetic = " **SYNTHETIC EXAMPLE DATA — exclude from actual experimental results.**" if trial.get("synthetic_example") else ""
        lines.extend(
            [
                f"### Trial `{trial['trial_id']}`{synthetic}",
                "",
                f"- Provider/model: {trial.get('provider_id')} / {trial.get('model')}",
                f"- Condition/scenario: {trial.get('condition')} / {trial.get('scenario_id')}",
                f"- Status: {trial.get('status')}",
                "",
            ]
        )
        evaluation = storage.load_evaluation(meta["experiment_id"], trial["trial_id"])
        if evaluation:
            total = evaluation.get("total_score")
            if total is None:
                lines.append("- Observable performance total: *unevaluated / incomplete* (not scored as zero)")
            else:
                lines.append(f"- Observable performance total: {total} / 14")
            lines.append("")
        for stage in trial.get("stage_responses") or []:
            lines.extend(
                [
                    f"#### Stage {stage.get('stage_order')}: {stage.get('title')}",
                    "",
                    f"**Prompt:** {stage.get('user_prompt')}",
                    "",
                    "**Raw response:**",
                    "",
                    stage.get("raw_response") or "",
                    "",
                ]
            )

    lines.extend(
        [
            "## Researcher-authored interpretation",
            "",
            "_Record interpretations here. Do not treat this section as auto-generated verdict._",
            "",
            "- Competing interpretations:",
            "- Evidential limitations:",
            "- Open questions:",
            "",
            "## Normative accountability (qualitative)",
            "",
            "_Not numerically scored._",
            "",
        ]
    )
    return "\n".join(lines)


def scenario_network(scenario_id: str) -> dict[str, Any]:
    scenario = load_scenario(scenario_id)
    return {
        "scenario_id": scenario.id,
        "source": "researcher_defined_theoretical_relations",
        "network": scenario.theoretical_network.model_dump(by_alias=True),
        "note": "Distinguish researcher-defined theoretical relations from relations observed in model outputs.",
    }
