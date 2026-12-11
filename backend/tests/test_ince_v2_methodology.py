"""Regression tests for INCE V1/V2 methodology corrections."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.evaluation.rubric import heuristic_ai_suggestions
from app.experiments.ince import storage
from app.experiments.ince.response_accounting import (
    aggregate_corpus,
    classify_stage_response,
    classify_trial,
)
from app.experiments.ince.runner import (
    PROTOCOL_V2,
    SCRIPTED_ACK_V1,
    _build_messages,
    create_experiment,
    run_experiment,
    validate_run_config,
    ExperimentConfigError,
)
from app.experiments.ince.scenarios import load_scenario, list_scenarios
from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    runs = tmp_path / "runs"
    exports = tmp_path / "exports"
    monkeypatch.setattr(storage, "INCE_RUNS", runs / "ince")
    monkeypatch.setattr(storage, "INCE_PILOT", runs / "ince_pilot")
    monkeypatch.setattr(storage, "INCE_FOLLOWUP", runs / "ince_followup")
    monkeypatch.setattr(storage, "INCE_V2", runs / "ince_v2")
    monkeypatch.setattr(storage, "INCE_V2_PILOT", runs / "ince_v2_pilot")
    monkeypatch.setattr(storage, "REPO_JOURNAL", tmp_path / "research_journal")
    from app.core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "runs_dir", runs)
    monkeypatch.setattr(config_mod.settings, "exports_dir", exports)
    storage.ensure_dirs()
    return TestClient(app)


def test_empty_response_unevaluable_not_scored():
    trial = {
        "stage_responses": [
            {
                "stage_id": "material_inference",
                "capacity": "material_inference",
                "raw_response": "",
                "finish_reason": "length",
            }
        ]
    }
    suggestions = heuristic_ai_suggestions(trial)
    row = suggestions["stages"]["material_inference"]
    assert row["unevaluable"] is True
    assert row["suggested_score"] is None


def test_length_terminated_classification():
    empty_length = classify_stage_response(
        {"raw_response": "", "finish_reason": "length"}
    )
    assert empty_length["empty_response"] is True
    assert empty_length["length_terminated_response"] is True
    assert empty_length["unevaluable_response"] is True
    assert empty_length["evaluable_response"] is False

    truncated = classify_stage_response(
        {"raw_response": "partial answer about Velin", "finish_reason": "length"}
    )
    assert truncated["nonempty_response"] is True
    assert truncated["potentially_truncated_response"] is True
    assert truncated["unevaluable_response"] is False


def test_incomplete_conversation_accounting():
    trial = {
        "experiment_id": "e",
        "trial_id": "t",
        "model": "deepseek",
        "scenario_id": "velin_novel",
        "stage_responses": [
            {"stage_id": f"s{i}", "raw_response": "", "finish_reason": "length"}
            for i in range(7)
        ],
    }
    row = classify_trial(trial)
    assert row["technically_incomplete_conversation"] is True
    assert row["empty_response_count"] == 7


def test_v1_preamble_only_first_stage_and_scripted_ack():
    scenario = load_scenario("velin_novel")
    first = _build_messages(scenario, [], "Q1", protocol_v2=False)
    roles = [m.role for m in first]
    assert roles[:3] == ["system", "user", "assistant"]
    assert first[1].content == scenario.preamble
    assert first[2].content == SCRIPTED_ACK_V1

    history = [
        {"role": "user", "content": "Q1"},
        {"role": "assistant", "content": "A1"},
    ]
    second = _build_messages(scenario, history, "Q2", protocol_v2=False)
    # No re-injection of preamble; no new scripted ack.
    assert scenario.preamble not in " ".join(m.content for m in second if m.role == "system")
    assert all(m.content != SCRIPTED_ACK_V1 for m in second)
    assert second[-1].content == "Q2"


def test_v2_preserves_stipulations_every_stage_without_scripted_ack():
    scenario = load_scenario("velin_novel_v2")
    first = _build_messages(scenario, [], "Q1", protocol_v2=True)
    assert first[0].role == "system"
    assert "OFFICIAL CONCEPT DOCUMENT" in first[0].content
    assert scenario.preamble.split("\n")[0] in first[0].content or "Velin" in first[0].content
    assert all(m.content != SCRIPTED_ACK_V1 for m in first)
    assert first[-1].content == "Q1"

    history = [
        {"role": "user", "content": "Q1"},
        {"role": "assistant", "content": "model-generated only"},
    ]
    second = _build_messages(scenario, history, "Q2", protocol_v2=True)
    assert "OFFICIAL CONCEPT DOCUMENT" in second[0].content
    assert all(m.content != SCRIPTED_ACK_V1 for m in second)
    # History contains only actual model turn.
    assert second[2].content == "model-generated only"


def test_v2_logs_exact_message_history(client: TestClient):
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock"}],
            "scenario_ids": ["copper_familiar_v2"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "protocol_v2": True,
            "confirm_spend": False,
            "start_immediately": False,
            "max_tokens": 800,
        },
    ).json()
    assert meta["experiment_id"].startswith("ince_v2_")
    assert meta["protocol_v2"] is True
    result = client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync").json()
    assert result["completed_trials"] == 1
    detail = client.get(f"/api/ince/experiments/{meta['experiment_id']}").json()
    trial = detail["trials"][0]
    assert trial["protocol_version"] == PROTOCOL_V2
    assert len(trial["stage_responses"]) == 7
    for stage in trial["stage_responses"]:
        assert stage.get("api_request_messages_verified") is True
        assert isinstance(stage.get("api_request_messages"), list)
        assert stage["api_request_messages"][0]["role"] == "system"
        # No scripted acknowledgment in logged payload.
        assert all(m.get("content") != SCRIPTED_ACK_V1 for m in stage["api_request_messages"])


def test_v1_and_v2_storage_roots_separate(client: TestClient):
    v1 = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock"}],
            "scenario_ids": ["copper_familiar"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "protocol_v2": False,
            "start_immediately": False,
        },
    ).json()
    v2 = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock"}],
            "scenario_ids": ["velin_novel_v2"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "protocol_v2": True,
            "start_immediately": False,
        },
    ).json()
    assert not v1["experiment_id"].startswith("ince_v2_")
    assert v2["experiment_id"].startswith("ince_v2_")
    assert storage.experiment_dir(v1["experiment_id"]).parent.name in {"ince", "ince_pilot"}
    assert storage.experiment_dir(v2["experiment_id"]).parent.name in {"ince_v2", "ince_v2_pilot"}


def test_automated_and_researcher_channels_remain_separate(client: TestClient):
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock"}],
            "scenario_ids": ["copper_familiar"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "start_immediately": True,
        },
    ).json()
    # wait for background? use run-sync instead
    eid = meta["experiment_id"]
    if meta.get("status") == "created":
        client.post(f"/api/ince/experiments/{eid}/run-sync")
    detail = client.get(f"/api/ince/experiments/{eid}").json()
    trial = detail["trials"][0]
    evaluation = storage.load_evaluation(eid, trial["trial_id"])
    assert evaluation is not None
    assert evaluation.get("total_score") is None  # researcher shell unevaluated
    # Heuristic suggestions are a separate structure when requested via API;
    # researcher stage scores remain null/missing.
    for row in evaluation["stage_scores"].values():
        assert row.get("score") is None


def test_v2_paid_requires_approval():
    with pytest.raises(ExperimentConfigError):
        validate_run_config(
            {
                "models": [
                    {
                        "provider_id": "openai_compatible",
                        "model": "gpt-4o-2024-11-20",
                        "label": "GPT-4o",
                    }
                ],
                "scenario_ids": ["copper_familiar_v2"],
                "trials_per_model_condition": 1,
                "pilot": False,
                "confirm_spend": True,
                "protocol_v2": True,
                "researcher_approved_paid_run": False,
            }
        )


def test_v2_scenarios_listed():
    ids = {s["id"] for s in list_scenarios()}
    assert "copper_familiar_v2" in ids
    assert "velin_novel_v2" in ids
    assert load_scenario("velin_novel_v2").preamble


def test_availability_audit_matches_review_table():
    """Reproduce independent-review counts from research_evidence if present."""
    root = Path(__file__).resolve().parents[2] / "research_evidence" / "raw_transcripts"
    core = [
        "ince_20261211T120910Z_1a29ee35",
        "ince_20261211T122602Z_1d9e3650",
        "ince_20261211T123554Z_d439405b",
        "ince_20261211T124029Z_f105a85a",
    ]
    if not all((root / e).exists() for e in core):
        pytest.skip("research_evidence corpus not present")

    import json

    trials = []
    for exp in core:
        for path in sorted((root / exp).glob("trial_*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            trials.append(
                {
                    "experiment_id": exp,
                    "trial_id": data["trial_id"],
                    "requested_model_identifier": data.get("requested_model_identifier"),
                    "scenario_id": data.get("scenario_id"),
                    "stage_responses": data.get("stage_responses_verbatim") or [],
                }
            )
    agg = aggregate_corpus(trials)
    assert agg["stage_record_count"] == 266
    assert agg["empty_response_count"] == 49
    assert agg["length_terminated_response_count"] == 66
