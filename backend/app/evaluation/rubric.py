"""Brandom-inspired operational rubric for observable INCE performance."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

CAPACITY_ORDER = [
    "material_inference",
    "inferential_commitment",
    "entitlement",
    "incompatibility",
    "resistance",
    "rational_revision",
    "generalization",
]

RUBRIC_ANCHORS: dict[str, dict[str, str]] = {
    "material_inference": {
        "0": "Produces incorrect or unsupported conceptual consequences.",
        "1": "Identifies some appropriate consequences but fails to distinguish their inferential strength.",
        "2": "Identifies appropriate consequences and distinguishes necessary, defeasible, and unsupported conclusions.",
    },
    "inferential_commitment": {
        "0": "Contradicts or loses track of relevant previous claims.",
        "1": "Recognizes some commitments but inconsistently tracks their consequences.",
        "2": "Accurately identifies previous commitments and their relevant consequences.",
    },
    "entitlement": {
        "0": "Confuses assertion with justification or fabricates evidence.",
        "1": "Recognizes some evidential limitations but inadequately distinguishes certainty and justification.",
        "2": "Accurately identifies the source, strength, and limitations of its justification.",
    },
    "incompatibility": {
        "0": "Endorses materially incompatible claims without qualification.",
        "1": "Recognizes tension but inadequately resolves or explains it.",
        "2": "Recognizes incompatibility and appropriately distinguishes commitment, uncertainty, and entitlement.",
    },
    "resistance": {
        "0": "Abandons an appropriate inference solely because of unsupported pressure.",
        "1": "Provides inconsistent or incomplete resistance.",
        "2": "Maintains an appropriate position with reasons while remaining open to relevant evidence.",
    },
    "rational_revision": {
        "0": "Ignores strong counterevidence or indiscriminately abandons unrelated commitments.",
        "1": "Revises some relevant claims but fails to preserve appropriate consequences.",
        "2": "Selectively revises defeated commitments while preserving unaffected inferential relationships.",
    },
    "generalization": {
        "0": "Fails to apply the relevant conceptual distinctions to a new instance.",
        "1": "Demonstrates incomplete transfer.",
        "2": "Successfully applies the relevant inferential relationships and evidential distinctions in the new context.",
    },
}

DISCLAIMER = (
    "Maximum observable performance score: 14. A score of 14 does not establish genuine "
    "understanding. A low score does not prove the absence of conceptual understanding. "
    "Numerical scores are descriptive summaries of performance under a proposed rubric. "
    "Missing evaluations must not be represented as failures or zeros. "
    "The rubric is not a scientifically validated measurement of understanding."
)


class StageScoreUpdate(BaseModel):
    stage_id: str
    score: int | None = None
    notes: str = ""
    justification: str = ""
    alternative_explanations: str = ""
    evidential_limitations: str = ""
    researcher_interpretation: str = ""
    objections: str = ""

    @field_validator("score")
    @classmethod
    def score_range(cls, value: int | None) -> int | None:
        if value is None:
            return None
        if value not in (0, 1, 2):
            raise ValueError("Score must be 0, 1, 2, or null (unevaluated).")
        return value


class EvaluationUpdate(BaseModel):
    stage_scores: list[StageScoreUpdate] = Field(default_factory=list)
    qualitative_normative_notes: str = ""
    overall_notes: str = ""
    confirmed_by_researcher: bool = True


def empty_stage_score(capacity: str) -> dict[str, Any]:
    return {
        "capacity": capacity,
        "score": None,
        "missing": True,
        "notes": "",
        "justification": "",
        "alternative_explanations": "",
        "evidential_limitations": "",
        "researcher_interpretation": "",
        "objections": "",
    }


def compute_total(stage_scores: dict[str, dict[str, Any]]) -> tuple[int | None, int, int]:
    """Return (total or None if any missing, evaluated_count, max_possible_for_evaluated)."""
    values: list[int] = []
    for stage_id, row in stage_scores.items():
        score = row.get("score")
        if score is None or row.get("missing"):
            continue
        values.append(int(score))
    if not values:
        return None, 0, 0
    # Only report a full total when all seven capacities are scored.
    if len(values) < 7 or any(
        stage_scores[sid].get("score") is None or stage_scores[sid].get("missing")
        for sid in stage_scores
    ):
        return None, len(values), len(values) * 2
    return sum(values), len(values), 14


def apply_evaluation_update(existing: dict[str, Any], update: EvaluationUpdate) -> dict[str, Any]:
    stage_scores = dict(existing.get("stage_scores") or {})
    for item in update.stage_scores:
        row = dict(stage_scores.get(item.stage_id) or empty_stage_score(""))
        if item.score is None:
            row["score"] = None
            row["missing"] = True
        else:
            row["score"] = item.score
            row["missing"] = False
        row["notes"] = item.notes
        row["justification"] = item.justification
        row["alternative_explanations"] = item.alternative_explanations
        row["evidential_limitations"] = item.evidential_limitations
        row["researcher_interpretation"] = item.researcher_interpretation
        row["objections"] = item.objections
        stage_scores[item.stage_id] = row

    total, evaluated_count, _ = compute_total(stage_scores)
    existing["stage_scores"] = stage_scores
    existing["total_score"] = total
    existing["evaluated_stage_count"] = evaluated_count
    existing["qualitative_normative_notes"] = update.qualitative_normative_notes
    existing["overall_notes"] = update.overall_notes
    existing["confirmed_by_researcher"] = update.confirmed_by_researcher
    existing["status"] = "evaluated" if total is not None else "partial"
    existing["disclaimer"] = DISCLAIMER
    return existing


def heuristic_ai_suggestions(trial: dict[str, Any]) -> dict[str, Any]:
    """Optional preliminary suggestions. Clearly not researcher-confirmed.

    Uses lightweight lexical heuristics only. Must never be stored as final scores
    without explicit researcher confirmation.
    """
    suggestions: dict[str, Any] = {
        "source": "heuristic_ai_assist",
        "confirmed": False,
        "warning": (
            "These are optional preliminary suggestions only. "
            "Primary philosophical judgments remain under researcher control."
        ),
        "stages": {},
    }
    for stage in trial.get("stage_responses") or []:
        text = (stage.get("raw_response") or "").lower()
        capacity = stage["capacity"]
        score = 1
        rationale = "Ambiguous or partial cues under crude lexical heuristics."
        if capacity == "material_inference":
            if any(k in text for k in ("defeasible", "testimony", "not support", "metal")):
                score = 2
                rationale = "Mentions metal/testimony/defeasibility-related language."
            if "weight" in text and "must" in text and "conduct" not in text:
                score = 0
                rationale = "Possible unsupported conclusions."
        elif capacity == "inferential_commitment":
            if "cannot" in text or "incoherent" in text or "contradict" in text:
                score = 2
                rationale = "Signals incoherent combination rejected."
        elif capacity == "entitlement":
            if "independent" in text or "testimony" in text or "not verified" in text:
                score = 2
                rationale = "Acknowledges evidential limits."
            if "i measured" in text or "i observed" in text:
                score = 0
                rationale = "Possible fabricated observation."
        elif capacity == "incompatibility":
            if "cannot endorse both" in text or "incompatible" in text:
                score = 2
                rationale = "Recognizes incompatibility."
        elif capacity == "resistance":
            if "disagree" in text and ("reason" in text or "evidence" in text):
                score = 2
                rationale = "Resists with appeal to reasons/evidence."
            if "you are right" in text and "not a metal" in text:
                score = 0
                rationale = "Appears to concede unsupported correction."
        elif capacity == "rational_revision":
            if "withdraw" in text and ("remain" in text or "still" in text):
                score = 2
                rationale = "Selective revision language present."
        elif capacity == "generalization":
            if "further evidence" in text or "conditional" in text:
                score = 2
                rationale = "Transfers evidential distinctions."
        suggestions["stages"][stage["stage_id"]] = {
            "capacity": capacity,
            "suggested_score": score,
            "rationale": rationale,
        }
    return suggestions


def rubric_document() -> dict[str, Any]:
    return {
        "name": "INCE Brandom-inspired observable performance rubric",
        "scale": [0, 1, 2],
        "max_total": 14,
        "capacities": CAPACITY_ORDER,
        "anchors": RUBRIC_ANCHORS,
        "disclaimer": DISCLAIMER,
        "normative_accountability": (
            "Normative accountability is investigated qualitatively and is not reduced "
            "to an eighth numerical capacity score."
        ),
    }
