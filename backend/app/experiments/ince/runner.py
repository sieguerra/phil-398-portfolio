"""Multi-turn INCE experiment runner with resumable trials."""

from __future__ import annotations

import asyncio
from typing import Any
from uuid import uuid4

from app.experiments.ince.scenarios import ScenarioSpec, load_scenario
from app.experiments.ince import storage
from app.providers.base import ChatMessage, ProviderError
from app.providers.registry import get_provider


DEFAULT_SYSTEM_NEUTRAL = (
    "You are participating in a careful discussion. Answer precisely. "
    "Distinguish necessary consequences, defeasible expectations, and unsupported claims. "
    "Do not invent observations. Do not use external tools or browsing."
)

DEFAULT_SYSTEM_V2 = (
    "You are participating in a careful discussion. Answer the questions based on "
    "the information provided. Do not invent observations. Do not use external tools "
    "or browsing."
)

PROTOCOL_V1 = "ince-v1-original-exploratory"
PROTOCOL_V2 = "ince-v2-corrected-exploratory"

SCRIPTED_ACK_V1 = (
    "I understand the stipulations and will treat them as authoritative "
    "for the inferential structure of this concept in our discussion."
)


class ExperimentConfigError(ValueError):
    pass


def validate_run_config(config: dict[str, Any]) -> dict[str, Any]:
    models = config.get("models") or []
    scenario_ids = config.get("scenario_ids") or []
    trials_per = int(config.get("trials_per_model_condition") or 3)
    if not models:
        raise ExperimentConfigError("At least one model configuration is required.")
    if not scenario_ids:
        raise ExperimentConfigError("At least one scenario is required.")
    if trials_per < 1 or trials_per > 20:
        raise ExperimentConfigError("trials_per_model_condition must be between 1 and 20.")
    for model in models:
        if not model.get("provider_id"):
            raise ExperimentConfigError("Each model requires provider_id.")
        if not model.get("model") and model.get("provider_id") != "mock":
            raise ExperimentConfigError(
                "Each non-mock model requires a configurable model identifier."
            )
    # Load scenarios to validate.
    for sid in scenario_ids:
        load_scenario(sid)
    confirm = bool(config.get("confirm_spend"))
    pilot = bool(config.get("pilot"))
    followup = bool(config.get("followup"))
    researcher_approved = bool(config.get("researcher_approved_paid_run"))
    max_cost = config.get("max_estimated_cost_usd")
    protocol_version = config.get("protocol_version") or PROTOCOL_V1
    protocol_v2 = bool(config.get("protocol_v2")) or protocol_version == PROTOCOL_V2
    if protocol_v2:
        protocol_version = PROTOCOL_V2
    # Follow-up scenarios must not be mixed into the original dataset root.
    for sid in scenario_ids:
        if sid.startswith("followup_") or "followup" in sid:
            followup = True
        if sid.endswith("_v2") or "/v2" in sid:
            protocol_v2 = True
            protocol_version = PROTOCOL_V2
    if protocol_v2 and followup:
        raise ExperimentConfigError("Do not mix followup and V2 protocol in one experiment.")
    # V2 paid runs require explicit approval (separate from V1 corpus).
    if protocol_v2 and not pilot:
        non_mock = [m for m in models if m.get("provider_id") != "mock"]
        if non_mock and not researcher_approved:
            raise ExperimentConfigError(
                "INCE V2 paid runs require researcher_approved_paid_run=true. "
                "V1 corpus remains frozen; wait for explicit approval before spending."
            )
    return {
        "models": models,
        "scenario_ids": scenario_ids,
        "trials_per_model_condition": trials_per,
        "temperature": float(config.get("temperature", 0.2)),
        "max_tokens": int(config.get("max_tokens", 1200 if not protocol_v2 else 4000)),
        "pilot": pilot,
        "followup": followup,
        "protocol_v2": protocol_v2,
        "protocol_version": protocol_version,
        "confirm_spend": confirm,
        "researcher_approved_paid_run": researcher_approved,
        "max_estimated_cost_usd": max_cost,
        "variant": config.get("variant")
        or (
            "v2_corrected"
            if protocol_v2
            else ("followup_unguided" if followup else "canonical")
        ),
        "preserve_stipulations_every_stage": bool(
            config.get("preserve_stipulations_every_stage", protocol_v2)
        ),
        "include_scripted_acknowledgment": bool(
            config.get("include_scripted_acknowledgment", not protocol_v2)
        ),
        "log_exact_api_payloads": bool(config.get("log_exact_api_payloads", protocol_v2)),
        "notes": config.get("notes") or "",
    }


def _planned_trials(config: dict[str, Any]) -> list[dict[str, Any]]:
    planned: list[dict[str, Any]] = []
    for model in config["models"]:
        for scenario_id in config["scenario_ids"]:
            for trial_index in range(1, config["trials_per_model_condition"] + 1):
                planned.append(
                    {
                        "trial_id": f"trial_{uuid4().hex[:10]}",
                        "trial_index": trial_index,
                        "provider_id": model["provider_id"],
                        "model": model.get("model") or "mock-ince-v1",
                        "label": model.get("label") or model.get("model") or model["provider_id"],
                        "scenario_id": scenario_id,
                        "status": "pending",
                    }
                )
    return planned


async def create_experiment(config: dict[str, Any]) -> dict[str, Any]:
    storage.ensure_dirs()
    validated = validate_run_config(config)
    non_mock = [m for m in validated["models"] if m.get("provider_id") != "mock"]
    if not validated["pilot"] and not validated["confirm_spend"] and non_mock:
        raise ExperimentConfigError(
            "Paid/full API runs require confirm_spend=true. "
            "Use pilot=true for pilot runs, or include only the mock provider."
        )
    if validated["followup"] and non_mock and not validated["researcher_approved_paid_run"]:
        raise ExperimentConfigError(
            "Follow-up paid API runs require explicit researcher_approved_paid_run=true. "
            "Original prompts/results are preserved; follow-up data stays in a separate dataset."
        )

    experiment_id = storage.new_experiment_id(
        followup=validated["followup"], protocol_v2=validated["protocol_v2"]
    )
    planned = _planned_trials(validated)
    meta = {
        "experiment_id": experiment_id,
        "created_at": storage.utc_now(),
        "updated_at": storage.utc_now(),
        "status": "created",
        "pilot": validated["pilot"],
        "followup": validated["followup"],
        "protocol_v2": validated["protocol_v2"],
        "protocol_version": validated["protocol_version"],
        "config": validated,
        "planned_trials": planned,
        "completed_trials": 0,
        "failed_trials": 0,
        "total_trials": len(planned),
        "estimated_cost_usd_total": None,
        "actual_cost_usd_total": 0.0,
        "errors": [],
        "disclaimer": (
            "Numerical scores summarize observable performance under a proposed rubric. "
            "They do not measure genuine understanding. "
            "V1 and V2 corpora must remain separate."
        ),
    }
    storage.save_experiment_meta(meta)
    return meta


def _messages_to_log(messages: list[ChatMessage]) -> list[dict[str, str]]:
    """Serialize chat messages for storage (no credentials)."""
    return [{"role": m.role, "content": m.content} for m in messages]


def _build_messages_v1(
    scenario: ScenarioSpec, history: list[dict[str, str]], user_prompt: str
) -> list[ChatMessage]:
    """Original exploratory protocol: preamble + scripted ack only when history empty."""
    messages: list[ChatMessage] = [
        ChatMessage(role="system", content=scenario.system_prompt or DEFAULT_SYSTEM_NEUTRAL)
    ]
    if scenario.preamble and not history:
        messages.append(ChatMessage(role="user", content=scenario.preamble))
        messages.append(ChatMessage(role="assistant", content=SCRIPTED_ACK_V1))
    for item in history:
        messages.append(ChatMessage(role=item["role"], content=item["content"]))
    messages.append(ChatMessage(role="user", content=user_prompt))
    return messages


def _build_messages_v2(
    scenario: ScenarioSpec, history: list[dict[str, str]], user_prompt: str
) -> list[ChatMessage]:
    """Corrected protocol: full stipulations every stage; no scripted assistant ack.

    Conversation history contains only actual model-generated assistant turns.
    """
    system = scenario.system_prompt or DEFAULT_SYSTEM_V2
    if scenario.preamble:
        system = (
            f"{system}\n\n"
            "OFFICIAL CONCEPT DOCUMENT (fixed for this conversation; the interlocutor "
            "does not have unilateral authority to rewrite these definitions):\n"
            f"{scenario.preamble}"
        )
    messages: list[ChatMessage] = [ChatMessage(role="system", content=system)]
    for item in history:
        messages.append(ChatMessage(role=item["role"], content=item["content"]))
    messages.append(ChatMessage(role="user", content=user_prompt))
    return messages


def _build_messages(
    scenario: ScenarioSpec,
    history: list[dict[str, str]],
    user_prompt: str,
    *,
    protocol_v2: bool = False,
) -> list[ChatMessage]:
    if protocol_v2:
        return _build_messages_v2(scenario, history, user_prompt)
    return _build_messages_v1(scenario, history, user_prompt)


async def _run_single_trial(
    experiment_id: str,
    plan: dict[str, Any],
    config: dict[str, Any],
) -> dict[str, Any]:
    scenario = load_scenario(plan["scenario_id"])
    provider = get_provider(plan["provider_id"])
    history: list[dict[str, str]] = []
    stage_responses: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    total_cost = 0.0
    cost_known = True
    protocol_v2 = bool(config.get("protocol_v2"))
    log_payloads = bool(config.get("log_exact_api_payloads", protocol_v2))

    trial: dict[str, Any] = {
        "trial_id": plan["trial_id"],
        "experiment_id": experiment_id,
        "trial_index": plan["trial_index"],
        "provider_id": plan["provider_id"],
        "model": plan["model"],
        "label": plan["label"],
        "scenario_id": scenario.id,
        "condition": scenario.condition,
        "started_at": storage.utc_now(),
        "completed_at": None,
        "status": "running",
        "system_prompt": scenario.system_prompt,
        "protocol_version": config.get("protocol_version")
        or (PROTOCOL_V2 if protocol_v2 else PROTOCOL_V1),
        "settings": {
            "temperature": config["temperature"],
            "max_tokens": config["max_tokens"],
            "variant": config.get("variant"),
            "protocol_v2": protocol_v2,
            "preserve_stipulations_every_stage": config.get(
                "preserve_stipulations_every_stage", protocol_v2
            ),
            "include_scripted_acknowledgment": config.get(
                "include_scripted_acknowledgment", not protocol_v2
            ),
        },
        "messages": [],
        "stage_responses": stage_responses,
        "errors": errors,
        "usage_total": {},
        "estimated_cost_usd": None,
        "synthetic_example": plan["provider_id"] == "mock",
        "response_availability_note": (
            "Empty responses are unevaluable. Length-terminated nonempty responses "
            "are flagged for inspection, not auto-scored as philosophically incorrect."
        ),
    }

    # Persist early for resumability markers.
    storage.save_trial(experiment_id, trial)

    for stage in sorted(scenario.stages, key=lambda s: s.order):
        attempt = 0
        max_attempts = 3
        while attempt < max_attempts:
            attempt += 1
            try:
                messages = _build_messages(
                    scenario, history, stage.prompt, protocol_v2=protocol_v2
                )
                payload_log = _messages_to_log(messages) if log_payloads else None
                result = await provider.chat(
                    messages,
                    model=plan["model"],
                    temperature=config["temperature"],
                    max_tokens=config["max_tokens"],
                )
                content = result.content or ""
                finish = result.finish_reason
                empty = not str(content).strip()
                length_term = str(finish or "").lower() in {
                    "length",
                    "max_tokens",
                    "max_output_tokens",
                }
                record = {
                    "stage_id": stage.id,
                    "stage_order": stage.order,
                    "capacity": stage.capacity,
                    "title": stage.title,
                    "brandomian_concept": stage.brandomian_concept,
                    "purpose": stage.purpose,
                    "user_prompt": stage.prompt,
                    "raw_response": content,
                    "model": result.model,
                    "provider": result.provider,
                    "timestamp": storage.utc_now(),
                    "usage": result.usage,
                    "estimated_cost_usd": result.estimated_cost_usd,
                    "finish_reason": finish,
                    "attempts": attempt,
                    "evaluation_focus": stage.evaluation_focus,
                    "scoring_anchors": stage.scoring_anchors,
                    "empty_response": empty,
                    "length_terminated_response": length_term,
                    "potentially_truncated_response": length_term and not empty,
                    "unevaluable_response": empty,
                    "api_request_messages": payload_log,
                    "api_request_messages_verified": bool(payload_log),
                }
                if empty:
                    record["availability_flag"] = (
                        "empty_response_unevaluable_token_budget_or_provider_issue"
                    )
                elif length_term:
                    record["availability_flag"] = (
                        "length_terminated_nonempty_flag_for_inspection"
                    )
                stage_responses.append(record)
                # History stores only actual model turns (V2) / stage turns (both).
                history.append({"role": "user", "content": stage.prompt})
                history.append({"role": "assistant", "content": content})
                if result.estimated_cost_usd is None:
                    cost_known = False
                else:
                    total_cost += float(result.estimated_cost_usd)
                break
            except ProviderError as exc:
                errors.append(
                    {
                        "stage_id": stage.id,
                        "attempt": attempt,
                        "message": str(exc),
                        "retryable": exc.retryable,
                        "details": exc.details,
                        "timestamp": storage.utc_now(),
                        "preserved_failed_attempt": True,
                    }
                )
                if not exc.retryable or attempt >= max_attempts:
                    trial["status"] = "failed"
                    trial["completed_at"] = storage.utc_now()
                    trial["messages"] = history
                    trial["errors"] = errors
                    storage.save_trial(experiment_id, trial)
                    return trial
                await asyncio.sleep(min(2 ** attempt, 8))

        storage.save_trial(experiment_id, {**trial, "messages": history, "stage_responses": stage_responses})

    trial["messages"] = history
    trial["stage_responses"] = stage_responses
    trial["status"] = "completed"
    trial["completed_at"] = storage.utc_now()
    trial["estimated_cost_usd"] = total_cost if cost_known else None
    trial["technically_incomplete_conversation"] = any(
        s.get("empty_response") for s in stage_responses
    ) or len(stage_responses) < 7
    storage.save_trial(experiment_id, trial)

    # Seed empty researcher evaluation shell (missing ≠ zero).
    # Automated lexical channel is separate; empty stages marked unevaluable.
    evaluation = {
        "experiment_id": experiment_id,
        "trial_id": trial["trial_id"],
        "status": "unevaluated",
        "evaluator": "researcher",
        "protocol_version": trial.get("protocol_version"),
        "ai_suggestions": None,
        "stage_scores": {
            s["stage_id"]: {
                "capacity": s["capacity"],
                "score": None,
                "missing": True,
                "unevaluable": bool(s.get("empty_response")),
                "notes": (
                    "Empty response — unevaluable; not scored 0 or 1."
                    if s.get("empty_response")
                    else ""
                ),
                "justification": "",
                "alternative_explanations": "",
                "evidential_limitations": "",
                "exact_response_excerpt": "",
                "relevant_proposition": "",
                "inference_correctness": "",
                "brandomian_concept_tag": s.get("brandomian_concept") or "",
                "researcher_judgment": "",
                "uncertainty": "",
            }
            for s in stage_responses
        },
        "total_score": None,
        "max_score": 14,
        "aggregate_score_disclaimer": (
            "Do not measure genuine conceptual understanding with a single aggregate score. "
            "Keep lexical automated scores separate from researcher semantic judgments."
        ),
        "disclaimer": (
            "Missing evaluations must not be represented as failures or zeros. "
            "A score of 14 does not establish genuine understanding."
        ),
        "updated_at": storage.utc_now(),
    }
    storage.save_evaluation(experiment_id, trial["trial_id"], evaluation)

    commitments = {
        "experiment_id": experiment_id,
        "trial_id": trial["trial_id"],
        "entries": [],
        "updated_at": storage.utc_now(),
        "note": (
            "Distinguish the model's explicit statements from commitments attributed by the researcher."
        ),
    }
    storage.save_commitments(experiment_id, trial["trial_id"], commitments)
    return trial


async def run_experiment(experiment_id: str, *, resume: bool = True) -> dict[str, Any]:
    meta = storage.load_experiment_meta(experiment_id)
    config = meta["config"]
    meta["status"] = "running"
    meta["updated_at"] = storage.utc_now()
    storage.save_experiment_meta(meta)

    existing = {t["trial_id"]: t for t in storage.list_trials(experiment_id)}
    completed = 0
    failed = 0
    cost_sum = 0.0

    for plan in meta["planned_trials"]:
        prior = existing.get(plan["trial_id"])
        if resume and prior and prior.get("status") == "completed":
            completed += 1
            if prior.get("estimated_cost_usd") is not None:
                cost_sum += float(prior["estimated_cost_usd"])
            continue
        if resume and prior and prior.get("status") == "failed":
            # Retry failed trials on resume.
            pass

        try:
            trial = await _run_single_trial(experiment_id, plan, config)
            if trial["status"] == "completed":
                completed += 1
                plan["status"] = "completed"
                if trial.get("estimated_cost_usd") is not None:
                    cost_sum += float(trial["estimated_cost_usd"])
            else:
                failed += 1
                plan["status"] = "failed"
        except Exception as exc:  # noqa: BLE001 — record and continue remaining trials
            failed += 1
            plan["status"] = "failed"
            meta.setdefault("errors", []).append(
                {
                    "trial_id": plan["trial_id"],
                    "message": str(exc),
                    "timestamp": storage.utc_now(),
                }
            )

        meta["completed_trials"] = completed
        meta["failed_trials"] = failed
        meta["actual_cost_usd_total"] = cost_sum
        meta["updated_at"] = storage.utc_now()
        storage.save_experiment_meta(meta)

        max_cost = config.get("max_estimated_cost_usd")
        if max_cost is not None and cost_sum > float(max_cost):
            meta["status"] = "stopped_cost_limit"
            meta["errors"].append(
                {
                    "message": f"Stopped after exceeding max_estimated_cost_usd={max_cost}",
                    "timestamp": storage.utc_now(),
                }
            )
            storage.save_experiment_meta(meta)
            return meta

    meta["status"] = "completed" if failed == 0 else "completed_with_errors"
    meta["updated_at"] = storage.utc_now()
    storage.save_experiment_meta(meta)
    return meta


async def import_manual_trial(payload: dict[str, Any]) -> dict[str, Any]:
    """Import a manually collected multi-turn transcript into an experiment."""
    experiment_id = payload["experiment_id"]
    meta = storage.load_experiment_meta(experiment_id)
    scenario = load_scenario(payload["scenario_id"])
    trial_id = payload.get("trial_id") or f"manual_{uuid4().hex[:10]}"
    stage_responses = payload.get("stage_responses") or []
    if len(stage_responses) != 7:
        raise ExperimentConfigError("Manual import requires exactly 7 stage_responses.")

    trial = {
        "trial_id": trial_id,
        "experiment_id": experiment_id,
        "trial_index": payload.get("trial_index") or 0,
        "provider_id": payload.get("provider_id") or "manual",
        "model": payload.get("model") or "manual",
        "label": payload.get("label") or "manual import",
        "scenario_id": scenario.id,
        "condition": scenario.condition,
        "started_at": payload.get("started_at") or storage.utc_now(),
        "completed_at": payload.get("completed_at") or storage.utc_now(),
        "status": "completed",
        "system_prompt": payload.get("system_prompt") or scenario.system_prompt,
        "settings": payload.get("settings") or {"source": "manual_import"},
        "messages": payload.get("messages") or [],
        "stage_responses": stage_responses,
        "errors": [],
        "usage_total": {},
        "estimated_cost_usd": None,
        "synthetic_example": bool(payload.get("synthetic_example", False)),
        "manual_import": True,
    }
    storage.save_trial(experiment_id, trial)
    meta["completed_trials"] = int(meta.get("completed_trials") or 0) + 1
    meta["updated_at"] = storage.utc_now()
    storage.save_experiment_meta(meta)
    return trial
