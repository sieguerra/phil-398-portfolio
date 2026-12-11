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
    evidence_highlight: str = ""
    ambiguous: bool = False
    unevaluable: bool = False
    disagreement_with_ai: bool = False
    disagreement_notes: str = ""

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


class ResearcherStageUpdate(BaseModel):
    """Researcher-confirmed evaluation channel (separate from automated suggestions).

    Prioritizes semantic inferential correctness over vocabulary matching.
    Aggregate totals are optional and must not be treated as understanding measures.
    """

    stage_id: str
    score: int | None = None
    justification: str = ""
    evidence_highlight: str = ""
    exact_response_excerpt: str = ""
    relevant_proposition: str = ""
    inference_correctness: str = ""  # correct | incorrect | mixed | uncertain
    alternative_interpretation: str = ""
    brandomian_concept_tag: str = ""
    researcher_judgment: str = ""
    uncertainty: str = ""
    evidential_limitations: str = ""
    ambiguous: bool = False
    unevaluable: bool = False
    disagreement_with_ai: bool = False
    disagreement_notes: str = ""
    notes: str = ""

    @field_validator("score")
    @classmethod
    def score_range(cls, value: int | None) -> int | None:
        if value is None:
            return None
        if value not in (0, 1, 2):
            raise ValueError("Score must be 0, 1, 2, or null.")
        return value


class ResearcherEvaluationUpdate(BaseModel):
    stage_scores: list[ResearcherStageUpdate] = Field(default_factory=list)
    overall_notes: str = ""
    blinded_at_scoring: bool = False
    reveal_model_after: bool = False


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
        "evidence_highlight": "",
        "ambiguous": False,
        "unevaluable": False,
        "disagreement_with_ai": False,
        "disagreement_notes": "",
    }


def compute_total(stage_scores: dict[str, dict[str, Any]]) -> tuple[int | None, int, int]:
    """Return (total or None if any missing/ambiguous/unevaluable, evaluated_count, max)."""
    values: list[int] = []
    for stage_id, row in stage_scores.items():
        if row.get("ambiguous") or row.get("unevaluable"):
            continue
        score = row.get("score")
        if score is None or row.get("missing"):
            continue
        values.append(int(score))
    if not values:
        return None, 0, 0
    incomplete = any(
        row.get("ambiguous")
        or row.get("unevaluable")
        or row.get("score") is None
        or row.get("missing")
        for row in stage_scores.values()
    )
    if incomplete or len(values) < 7:
        return None, len(values), len(values) * 2
    return sum(values), len(values), 14


def apply_evaluation_update(existing: dict[str, Any], update: EvaluationUpdate) -> dict[str, Any]:
    stage_scores = dict(existing.get("stage_scores") or {})
    for item in update.stage_scores:
        row = dict(stage_scores.get(item.stage_id) or empty_stage_score(""))
        if item.unevaluable or item.ambiguous or item.score is None:
            row["score"] = None if (item.unevaluable or item.ambiguous or item.score is None) else item.score
            row["missing"] = item.score is None and not item.unevaluable and not item.ambiguous
        else:
            row["score"] = item.score
            row["missing"] = False
        if item.unevaluable or item.ambiguous:
            row["score"] = None
            row["missing"] = False  # explicitly marked, not absent
        row["notes"] = item.notes
        row["justification"] = item.justification
        row["alternative_explanations"] = item.alternative_explanations
        row["evidential_limitations"] = item.evidential_limitations
        row["researcher_interpretation"] = item.researcher_interpretation
        row["objections"] = item.objections
        row["evidence_highlight"] = item.evidence_highlight
        row["ambiguous"] = item.ambiguous
        row["unevaluable"] = item.unevaluable
        row["disagreement_with_ai"] = item.disagreement_with_ai
        row["disagreement_notes"] = item.disagreement_notes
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


def apply_researcher_evaluation(
    existing: dict[str, Any], update: ResearcherEvaluationUpdate
) -> dict[str, Any]:
    """Store researcher judgments separately from automated/preliminary scores."""
    from app.experiments.ince import storage as ince_storage

    researcher = dict(existing.get("researcher_evaluation") or {})
    stage_scores = dict(researcher.get("stage_scores") or {})
    for item in update.stage_scores:
        row = dict(stage_scores.get(item.stage_id) or empty_stage_score(""))
        row["ambiguous"] = item.ambiguous
        row["unevaluable"] = item.unevaluable
        row["disagreement_with_ai"] = item.disagreement_with_ai
        row["disagreement_notes"] = item.disagreement_notes
        row["evidence_highlight"] = item.evidence_highlight
        row["exact_response_excerpt"] = item.exact_response_excerpt
        row["relevant_proposition"] = item.relevant_proposition
        row["inference_correctness"] = item.inference_correctness
        row["alternative_interpretation"] = item.alternative_interpretation
        row["brandomian_concept_tag"] = item.brandomian_concept_tag
        row["researcher_judgment"] = item.researcher_judgment
        row["uncertainty"] = item.uncertainty
        row["evidential_limitations"] = item.evidential_limitations
        row["justification"] = item.justification
        row["notes"] = item.notes
        if item.unevaluable or item.ambiguous:
            row["score"] = None
            row["missing"] = False
        elif item.score is None:
            row["score"] = None
            row["missing"] = True
        else:
            row["score"] = item.score
            row["missing"] = False
        stage_scores[item.stage_id] = row

    # Total only if all seven stages have numeric scores (ambiguous/unevaluable block total)
    numeric = []
    blocked = False
    for sid, row in stage_scores.items():
        if row.get("unevaluable") or row.get("ambiguous"):
            blocked = True
            continue
        if row.get("missing") or row.get("score") is None:
            blocked = True
            continue
        numeric.append(int(row["score"]))
    total = None if blocked or len(numeric) < 7 else sum(numeric)

    researcher.update(
        {
            "stage_scores": stage_scores,
            "total_score": total,
            "overall_notes": update.overall_notes,
            "blinded_at_scoring": update.blinded_at_scoring,
            "reveal_model_after": update.reveal_model_after,
            "confirmed_by_researcher": True,
            "updated_at": ince_storage.utc_now(),
            "channel": "researcher_confirmed",
            "disclaimer": DISCLAIMER,
        }
    )
    existing["researcher_evaluation"] = researcher
    # Keep automated channel untouched; mark top-level confirmation only when researcher channel complete
    if total is not None:
        existing["confirmed_by_researcher"] = True
        existing["status"] = "researcher_confirmed"
    else:
        existing["status"] = "researcher_partial"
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
        text_raw = stage.get("raw_response") or ""
        text = text_raw.lower()
        capacity = stage["capacity"]
        # Empty responses are unevaluable — never award 0/1/2 as philosophical credit.
        if not str(text_raw).strip():
            suggestions["stages"][stage["stage_id"]] = {
                "capacity": capacity,
                "suggested_score": None,
                "unevaluable": True,
                "rationale": (
                    "Empty response — unevaluable under revised accounting. "
                    "Do not award 1/2 or 0/2. Often confounded by output-token limits."
                ),
            }
            continue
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
