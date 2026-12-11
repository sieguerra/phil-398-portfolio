"""Tests for audit, researcher evaluation, follow-up gating, notebook, explorer."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.experiments.ince import storage
from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    runs = tmp_path / "runs"
    exports = tmp_path / "exports"
    monkeypatch.setattr(storage, "INCE_RUNS", runs / "ince")
    monkeypatch.setattr(storage, "INCE_PILOT", runs / "ince_pilot")
    monkeypatch.setattr(storage, "INCE_FOLLOWUP", runs / "ince_followup")
    monkeypatch.setattr(storage, "REPO_JOURNAL", tmp_path / "research_journal")
    from app.core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "runs_dir", runs)
    monkeypatch.setattr(config_mod.settings, "exports_dir", exports)
    storage.ensure_dirs()
    return TestClient(app)


def test_followup_scenario_loads(client: TestClient):
    r = client.get("/api/ince/scenarios/followup_unguided_copper")
    assert r.status_code == 200
    assert r.json()["id"] == "followup_unguided_copper"


def test_followup_paid_requires_approval(client: TestClient):
    resp = client.post(
        "/api/ince/experiments",
        json={
            "models": [{"provider_id": "openai_compatible", "model": "gpt-4.1-mini"}],
            "scenario_ids": ["followup_unguided_copper"],
            "trials_per_model_condition": 1,
            "pilot": False,
            "followup": True,
            "confirm_spend": True,
            "researcher_approved_paid_run": False,
            "start_immediately": False,
        },
    )
    assert resp.status_code == 400
    assert "researcher_approved_paid_run" in resp.json()["detail"]


def test_researcher_eval_separate_from_auto(client: TestClient):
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
    trial_id = meta["planned_trials"][0]["trial_id"]
    # Blind fetch hides model
    blind = client.get(
        f"/api/ince/experiments/{meta['experiment_id']}/trials/{trial_id}?blind=true"
    ).json()
    assert blind["blind"] is True
    assert blind["trial"]["model"] == "HIDDEN_UNTIL_EVAL_COMPLETE"
    assert blind["evaluation"].get("automated_hidden") is True

    body = {
        "blinded_at_scoring": True,
        "overall_notes": "manual",
        "stage_scores": [
            {
                "stage_id": sid,
                "score": 2,
                "justification": "ok",
                "evidence_highlight": "quote",
                "ambiguous": False,
                "unevaluable": False,
                "disagreement_with_ai": True,
                "disagreement_notes": "AI too generous",
            }
            for sid in [
                "material_inference",
                "inferential_commitment",
                "entitlement",
                "incompatibility",
                "resistance",
                "rational_revision",
                "generalization",
            ]
        ],
    }
    saved = client.put(
        f"/api/ince/experiments/{meta['experiment_id']}/trials/{trial_id}/researcher-evaluation",
        json=body,
    ).json()
    assert saved["researcher_evaluation"]["confirmed_by_researcher"] is True
    assert saved["researcher_evaluation"]["total_score"] == 14

    evaluation = storage.load_evaluation(meta["experiment_id"], trial_id)
    assert "researcher_evaluation" in evaluation


def test_audit_and_analysis_endpoints(client: TestClient):
    assert client.get("/api/ince/audit").status_code == 200
    assert client.get("/api/ince/analysis/stages").status_code == 200
    assert client.get("/api/ince/explorer").status_code == 200
    assert client.get("/api/ince/followup/info").status_code == 200


def test_notebook_and_professor_export(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from app.core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "exports_dir", tmp_path / "exports")
    nb = client.get("/api/ince/notebook").json()
    assert "sections" in nb
    section_id = nb["sections"][0]["id"]
    updated = client.put(
        f"/api/ince/notebook/sections/{section_id}",
        json={"notes": {"raw_observation": "test observation only"}},
    ).json()
    assert updated["sections"][0]["notes"]["raw_observation"] == "test observation only"
    exported = client.post("/api/ince/export/professor").json()
    assert Path(exported["export_dir"]).exists()
