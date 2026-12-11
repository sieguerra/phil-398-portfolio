"""API routes for the Inferential and Normative Competence Experiment."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from app.evaluation.rubric import (
    EvaluationUpdate,
    apply_evaluation_update,
    heuristic_ai_suggestions,
    rubric_document,
)
from app.experiments.ince import storage
from app.experiments.ince.export import export_experiment, scenario_network
from app.experiments.ince.runner import (
    ExperimentConfigError,
    create_experiment,
    import_manual_trial,
    run_experiment,
)
from app.experiments.ince.scenarios import list_scenarios, load_scenario
from app.providers.registry import list_providers
from app.services import llm_config as llm_config_service

router = APIRouter(prefix="/ince", tags=["ince"])


class RunRequest(BaseModel):
    models: list[dict[str, Any]] = Field(
        default_factory=lambda: [
            {"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock A"},
            {"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock B"},
        ]
    )
    scenario_ids: list[str] = Field(default_factory=lambda: ["copper_familiar", "velin_novel"])
    trials_per_model_condition: int = 3
    temperature: float = 0.2
    max_tokens: int = 1200
    pilot: bool = True
    confirm_spend: bool = False
    max_estimated_cost_usd: float | None = None
    variant: str = "canonical"
    notes: str = ""
    start_immediately: bool = True


class CommitmentEntry(BaseModel):
    stage_id: str
    claim: str
    status: str
    source: str = "researcher_attributed"
    explicit_text: str = ""
    notes: str = ""


class CommitmentsUpdate(BaseModel):
    entries: list[CommitmentEntry]


class JournalCreate(BaseModel):
    title: str
    body: str
    category: str = "observations"
    tags: list[str] = Field(default_factory=list)


class JournalUpdate(BaseModel):
    title: str | None = None
    body: str | None = None
    category: str | None = None
    tags: list[str] | None = None


class ManualImportRequest(BaseModel):
    experiment_id: str
    scenario_id: str
    stage_responses: list[dict[str, Any]]
    messages: list[dict[str, str]] = Field(default_factory=list)
    provider_id: str = "manual"
    model: str = "manual"
    label: str = "manual import"
    synthetic_example: bool = False
    system_prompt: str | None = None


class ProviderSlotBody(BaseModel):
    provider_id: str
    base_url: str = ""
    api_key: str = ""
    model: str = ""
    label: str = ""


@router.get("/overview")
def get_overview() -> dict[str, Any]:
    experiments = storage.list_experiments()
    return {
        "title": "From Pattern Recognition to Conceptual Understanding: A Brandomian Investigation of Large Language Models",
        "experiment_name": "The Inferential and Normative Competence Experiment (INCE)",
        "research_question": (
            "To what extent do LLMs exhibit the inferential and normative capacities that Brandom "
            "associates with conceptual understanding, and what does this imply about the criteria "
            "by which we attribute understanding to artificial intelligence?"
        ),
        "distinctions": [
            "Statistical association",
            "Inferential competence",
            "Observable responsiveness to normative demands",
            "Genuine participation in normative discursive practices",
        ],
        "neutrality_note": (
            "The project remains philosophically neutral regarding whether LLMs genuinely understand language."
        ),
        "default_configuration": {
            "models": 2,
            "conditions": 2,
            "trials_per_model_condition": 3,
            "stages": 7,
            "conversations": 12,
            "primary_responses": 84,
        },
        "status": {
            "experiment_count": len(experiments),
            "latest": experiments[0] if experiments else None,
        },
        "methodological_limitations": [
            "Small sample sizes do not support strong causal or statistical claims.",
            "Observable performance does not automatically establish genuine normative status.",
            "Provider settings may differ; record differences rather than pretend identity.",
            "Stipulated concepts in prompts do not eliminate training influences.",
        ],
    }


@router.get("/scenarios")
def get_scenarios() -> list[dict[str, Any]]:
    return list_scenarios()


@router.get("/scenarios/{scenario_id}")
def get_scenario(scenario_id: str) -> dict[str, Any]:
    try:
        return load_scenario(scenario_id).model_dump(by_alias=True)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/scenarios/{scenario_id}/network")
def get_scenario_network(scenario_id: str) -> dict[str, Any]:
    try:
        return scenario_network(scenario_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/providers")
def get_providers() -> dict[str, Any]:
    return {
        "providers": [p.model_dump() for p in list_providers()],
        "configured_slots": [s.model_dump() for s in llm_config_service.public_provider_slots()],
    }


@router.put("/providers/slots")
def put_provider_slot(body: ProviderSlotBody) -> dict[str, Any]:
    slot = llm_config_service.save_provider_slot(
        llm_config_service.ProviderSlotUpdate(**body.model_dump())
    )
    return slot.model_dump()


@router.get("/rubric")
def get_rubric() -> dict[str, Any]:
    return rubric_document()


@router.get("/experiments")
def get_experiments() -> list[dict[str, Any]]:
    return storage.list_experiments()


@router.get("/experiments/{experiment_id}")
def get_experiment(experiment_id: str) -> dict[str, Any]:
    try:
        meta = storage.load_experiment_meta(experiment_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    trials = storage.list_trials(experiment_id)
    return {"experiment": meta, "trials": trials}


@router.post("/experiments")
async def post_experiment(body: RunRequest, background: BackgroundTasks) -> dict[str, Any]:
    try:
        meta = await create_experiment(body.model_dump())
    except ExperimentConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if body.start_immediately:
        background.add_task(run_experiment, meta["experiment_id"], resume=True)
        meta["status"] = "queued"
        storage.save_experiment_meta(meta)
    return meta


@router.post("/experiments/{experiment_id}/run")
async def post_run(experiment_id: str, background: BackgroundTasks, resume: bool = True) -> dict[str, Any]:
    try:
        storage.load_experiment_meta(experiment_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    background.add_task(run_experiment, experiment_id, resume=resume)
    return {"experiment_id": experiment_id, "status": "queued", "resume": resume}


@router.post("/experiments/{experiment_id}/run-sync")
async def post_run_sync(experiment_id: str, resume: bool = True) -> dict[str, Any]:
    """Synchronous runner for tests and small pilot batches."""
    try:
        return await run_experiment(experiment_id, resume=resume)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExperimentConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/experiments/{experiment_id}/trials/{trial_id}")
def get_trial(experiment_id: str, trial_id: str) -> dict[str, Any]:
    try:
        trial = storage.load_trial(experiment_id, trial_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {
        "trial": trial,
        "evaluation": storage.load_evaluation(experiment_id, trial_id),
        "commitments": storage.load_commitments(experiment_id, trial_id),
    }


@router.put("/experiments/{experiment_id}/trials/{trial_id}/evaluation")
def put_evaluation(experiment_id: str, trial_id: str, body: EvaluationUpdate) -> dict[str, Any]:
    existing = storage.load_evaluation(experiment_id, trial_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Evaluation shell not found")
    updated = apply_evaluation_update(existing, body)
    updated["updated_at"] = storage.utc_now()
    storage.save_evaluation(experiment_id, trial_id, updated)
    return updated


@router.post("/experiments/{experiment_id}/trials/{trial_id}/ai-suggest")
def post_ai_suggest(experiment_id: str, trial_id: str) -> dict[str, Any]:
    try:
        trial = storage.load_trial(experiment_id, trial_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    suggestions = heuristic_ai_suggestions(trial)
    evaluation = storage.load_evaluation(experiment_id, trial_id) or {}
    evaluation["ai_suggestions"] = suggestions
    evaluation["updated_at"] = storage.utc_now()
    storage.save_evaluation(experiment_id, trial_id, evaluation)
    return suggestions


@router.put("/experiments/{experiment_id}/trials/{trial_id}/commitments")
def put_commitments(experiment_id: str, trial_id: str, body: CommitmentsUpdate) -> dict[str, Any]:
    payload = {
        "experiment_id": experiment_id,
        "trial_id": trial_id,
        "entries": [e.model_dump() for e in body.entries],
        "updated_at": storage.utc_now(),
        "note": (
            "Distinguish the model's explicit statements from commitments attributed by the researcher."
        ),
    }
    storage.save_commitments(experiment_id, trial_id, payload)
    return payload


@router.post("/import")
async def post_import(body: ManualImportRequest) -> dict[str, Any]:
    try:
        return await import_manual_trial(body.model_dump())
    except (ExperimentConfigError, FileNotFoundError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/experiments/{experiment_id}/export")
def post_export(experiment_id: str) -> dict[str, Any]:
    try:
        return export_experiment(experiment_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/results/summary")
def results_summary() -> dict[str, Any]:
    experiments = storage.list_experiments()
    by_model: dict[str, list[float]] = {}
    by_condition: dict[str, list[float]] = {}
    by_stage: dict[str, list[float]] = {}
    unevaluated = 0
    scored_trials = 0
    synthetic = 0

    for meta in experiments:
        if meta.get("pilot"):
            # Keep pilot separate from main summaries unless explicitly requested later.
            continue
        for trial in storage.list_trials(meta["experiment_id"]):
            if trial.get("synthetic_example"):
                synthetic += 1
                continue
            evaluation = storage.load_evaluation(meta["experiment_id"], trial["trial_id"])
            if not evaluation:
                unevaluated += 1
                continue
            total = evaluation.get("total_score")
            if total is None:
                unevaluated += 1
            else:
                scored_trials += 1
                key = f"{trial.get('provider_id')}:{trial.get('model')}"
                by_model.setdefault(key, []).append(float(total))
                by_condition.setdefault(str(trial.get("condition")), []).append(float(total))
            for stage_id, row in (evaluation.get("stage_scores") or {}).items():
                if row.get("missing") or row.get("score") is None:
                    continue
                by_stage.setdefault(row.get("capacity") or stage_id, []).append(float(row["score"]))

    def avg(values: list[float]) -> float | None:
        return sum(values) / len(values) if values else None

    return {
        "label": "Observable inferential and normative-response performance",
        "not_understanding_percentage": True,
        "scored_trials": scored_trials,
        "unevaluated_or_incomplete": unevaluated,
        "synthetic_excluded": synthetic,
        "by_model_mean": {k: avg(v) for k, v in by_model.items()},
        "by_condition_mean": {k: avg(v) for k, v in by_condition.items()},
        "by_stage_mean": {k: avg(v) for k, v in by_stage.items()},
        "disclaimer": rubric_document()["disclaimer"],
    }


@router.get("/journal")
def get_journal() -> list[dict[str, Any]]:
    return storage.list_journal_entries()


@router.post("/journal")
def post_journal(body: JournalCreate) -> dict[str, Any]:
    return storage.append_journal_entry(body.model_dump())


@router.put("/journal/{entry_id}")
def put_journal(entry_id: str, body: JournalUpdate) -> dict[str, Any]:
    patch = {k: v for k, v in body.model_dump().items() if v is not None}
    try:
        return storage.update_journal_entry(entry_id, patch)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/philosophy/normative-prompts")
def normative_prompts() -> dict[str, Any]:
    return {
        "section": "Normative accountability (qualitative)",
        "note": "Do not reduce these to a numerical score.",
        "questions": [
            "Does the model undertake a commitment, or merely produce a sentence expressing one?",
            "Does the model possess an entitlement, or merely describe circumstances under which a human would be entitled?",
            "Is the model genuinely responsive to reasons, or does it reproduce learned patterns associated with reason-responsive discourse?",
            "Are these alternative explanations necessarily incompatible?",
            "Can an LLM be held responsible within a normative social practice?",
            "Who undertakes responsibility for the model's output: the model, user, developer, institution, or human-AI system?",
            "Is persistent memory necessary for maintaining normative commitments?",
            "Would requiring consciousness introduce a criterion not justified by inferentialism itself?",
            "What would distinguish genuine normative participation from a sufficiently sophisticated simulation?",
            "Are the same standards being applied consistently to human and artificial agents?",
        ],
        "researcher_notes_field": "Record competing interpretations; do not auto-generate a definitive verdict.",
    }
