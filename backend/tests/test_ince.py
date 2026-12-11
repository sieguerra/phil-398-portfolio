"""Tests for INCE scenarios, runner, rubric, export, and commitments."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.evaluation.rubric import EvaluationUpdate, StageScoreUpdate, apply_evaluation_update, compute_total
from app.experiments.ince import storage
from app.experiments.ince.export import export_experiment
from app.experiments.ince.runner import create_experiment, run_experiment
from app.experiments.ince.scenarios import load_scenario, list_scenarios
from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    runs = tmp_path / "runs"
    exports = tmp_path / "exports"
    monkeypatch.setattr(storage, "INCE_RUNS", runs / "ince")
    monkeypatch.setattr(storage, "INCE_PILOT", runs / "ince_pilot")
    monkeypatch.setattr(storage, "REPO_JOURNAL", tmp_path / "research_journal")
    from app.core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "runs_dir", runs)
    monkeypatch.setattr(config_mod.settings, "exports_dir", exports)
    storage.ensure_dirs()
    return TestClient(app)


def test_scenario_loading():
    scenarios = list_scenarios()
    ids = {s["id"] for s in scenarios}
    assert "copper_familiar" in ids
    assert "velin_novel" in ids
    copper = load_scenario("copper_familiar")
    assert len(copper.stages) == 7
    assert copper.stages[0].capacity == "material_inference"
    velin = load_scenario("velin_novel")
    assert "Velin" in velin.concept_term
    assert velin.preamble


def test_conversation_history_preserved(client: TestClient):
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1", "label": "Mock"}],
            "scenario_ids": ["copper_familiar"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "confirm_spend": False,
            "start_immediately": False,
        },
    ).json()
    result = client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync").json()
    assert result["completed_trials"] == 1
    detail = client.get(f"/api/ince/experiments/{meta['experiment_id']}").json()
    trial = detail["trials"][0]
    assert trial["status"] == "completed"
    assert len(trial["stage_responses"]) == 7
    # History should accumulate user/assistant turns for 7 stages.
    assert len(trial["messages"]) == 14
    # Later stage prompt is present; earlier assistant content remains in history.
    assert trial["messages"][0]["role"] == "user"
    assert "copper" in trial["messages"][0]["content"].lower()
    assert trial["messages"][1]["role"] == "assistant"


def test_stage_sequencing():
    copper = load_scenario("copper_familiar")
    assert [s.order for s in copper.stages] == list(range(1, 8))


def test_rubric_scoring_and_missing_not_zero():
    evaluation = {
        "stage_scores": {
            "material_inference": {"capacity": "material_inference", "score": None, "missing": True},
            "inferential_commitment": {
                "capacity": "inferential_commitment",
                "score": 2,
                "missing": False,
            },
        }
    }
    total, evaluated, _ = compute_total(evaluation["stage_scores"])
    assert total is None
    assert evaluated == 1

    updated = apply_evaluation_update(
        {
            "stage_scores": {
                sid: {"capacity": sid, "score": None, "missing": True}
                for sid in [
                    "material_inference",
                    "inferential_commitment",
                    "entitlement",
                    "incompatibility",
                    "resistance",
                    "rational_revision",
                    "generalization",
                ]
            }
        },
        EvaluationUpdate(
            stage_scores=[
                StageScoreUpdate(stage_id=sid, score=2, justification="test")
                for sid in [
                    "material_inference",
                    "inferential_commitment",
                    "entitlement",
                    "incompatibility",
                    "resistance",
                    "rational_revision",
                    "generalization",
                ]
            ]
        ),
    )
    assert updated["total_score"] == 14
    assert updated["status"] == "evaluated"


def test_commitment_tracking(client: TestClient):
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1"}],
            "scenario_ids": ["velin_novel"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "start_immediately": False,
        },
    ).json()
    client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync")
    trial_id = meta["planned_trials"][0]["trial_id"]
    payload = {
        "entries": [
            {
                "stage_id": "material_inference",
                "claim": "Arin is currently a Velin",
                "status": "conditionally_endorsed",
                "source": "researcher_attributed",
                "explicit_text": "based on registry report",
                "notes": "",
            }
        ]
    }
    resp = client.put(
        f"/api/ince/experiments/{meta['experiment_id']}/trials/{trial_id}/commitments",
        json=payload,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["entries"][0]["status"] == "conditionally_endorsed"


def test_export(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from app.core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "exports_dir", tmp_path / "exports")
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1"}],
            "scenario_ids": ["copper_familiar"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "start_immediately": False,
        },
    ).json()
    client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync")
    exported = client.post(f"/api/ince/experiments/{meta['experiment_id']}/export").json()
    assert Path(exported["export_dir"]).exists()
    files = {Path(f).name for f in exported["files"]}
    assert "raw_transcripts.json" in files
    assert "stage_evaluations.csv" in files
    assert "experimental_report.md" in files


def test_provider_error_handling():
    from app.providers.base import ProviderError
    from app.providers.openai_compatible import OpenAICompatibleProvider
    import anyio

    provider = OpenAICompatibleProvider(base_url="", api_key="")

    async def _call():
        with pytest.raises(ProviderError):
            await provider.chat([], model="gpt-4o-mini")

    anyio.run(_call)


def test_experiment_resumption(client: TestClient):
    meta = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "mock", "model": "mock-ince-v1"}],
            "scenario_ids": ["copper_familiar", "velin_novel"],
            "trials_per_model_condition": 1,
            "pilot": True,
            "start_immediately": False,
        },
    ).json()
    first = client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync").json()
    assert first["completed_trials"] == 2
    second = client.post(f"/api/ince/experiments/{meta['experiment_id']}/run-sync?resume=true").json()
    assert second["completed_trials"] == 2
    # Still only two trial artifacts
    detail = client.get(f"/api/ince/experiments/{meta['experiment_id']}").json()
    assert len(detail["trials"]) == 2


def test_spend_confirmation_required_for_non_mock(client: TestClient):
    resp = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "openai_compatible", "model": "gpt-4o-mini"}],
            "scenario_ids": ["copper_familiar"],
            "trials_per_model_condition": 1,
            "pilot": False,
            "confirm_spend": False,
            "start_immediately": False,
        },
    )
    assert resp.status_code == 400
    assert "confirm_spend" in resp.json()["detail"]


def test_overview_and_rubric(client: TestClient):
    overview = client.get("/api/ince/overview").json()
    assert "research_question" in overview
    rubric = client.get("/api/ince/rubric").json()
    assert rubric["max_total"] == 14
