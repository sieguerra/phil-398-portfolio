"""Filesystem persistence for INCE runs, evaluations, and journal entries."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.config import settings

INCE_RUNS = settings.runs_dir / "ince"
INCE_PILOT = settings.runs_dir / "ince_pilot"
INCE_FOLLOWUP = settings.runs_dir / "ince_followup"
INCE_V2 = settings.runs_dir / "ince_v2"
INCE_V2_PILOT = settings.runs_dir / "ince_v2_pilot"
JOURNAL_DIR = settings.datasets_dir.parent / "research_journal"
# Prefer repo-level research_journal when present.
from app.core.config import REPO_ROOT

REPO_JOURNAL = REPO_ROOT / "research_journal"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_dirs() -> None:
    INCE_RUNS.mkdir(parents=True, exist_ok=True)
    INCE_PILOT.mkdir(parents=True, exist_ok=True)
    INCE_FOLLOWUP.mkdir(parents=True, exist_ok=True)
    INCE_V2.mkdir(parents=True, exist_ok=True)
    INCE_V2_PILOT.mkdir(parents=True, exist_ok=True)
    REPO_JOURNAL.mkdir(parents=True, exist_ok=True)
    settings.exports_dir.mkdir(parents=True, exist_ok=True)


def runs_root(*, pilot: bool, followup: bool = False, protocol_v2: bool = False) -> Path:
    if protocol_v2:
        return INCE_V2_PILOT if pilot else INCE_V2
    if followup:
        return INCE_FOLLOWUP
    return INCE_PILOT if pilot else INCE_RUNS


def new_experiment_id(*, followup: bool = False, protocol_v2: bool = False) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if protocol_v2:
        prefix = "ince_v2"
    elif followup:
        prefix = "ince_followup"
    else:
        prefix = "ince"
    return f"{prefix}_{stamp}_{uuid4().hex[:8]}"


def experiment_dir(
    experiment_id: str,
    *,
    pilot: bool | None = None,
    followup: bool | None = None,
    protocol_v2: bool | None = None,
) -> Path:
    eid = str(experiment_id)
    if protocol_v2 is True or eid.startswith("ince_v2_"):
        root = INCE_V2_PILOT if pilot else INCE_V2
        if pilot is None:
            # Resolve by existence when pilot not specified.
            for candidate in (INCE_V2, INCE_V2_PILOT):
                path = candidate / experiment_id
                if path.exists():
                    return path
            return INCE_V2 / experiment_id
        return root / experiment_id
    if followup is True or eid.startswith("ince_followup_"):
        return INCE_FOLLOWUP / experiment_id
    if pilot is True:
        return INCE_PILOT / experiment_id
    if pilot is False and followup is False:
        return INCE_RUNS / experiment_id
    for root in (INCE_RUNS, INCE_PILOT, INCE_FOLLOWUP, INCE_V2, INCE_V2_PILOT):
        path = root / experiment_id
        if path.exists():
            return path
    return INCE_RUNS / experiment_id


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def save_experiment_meta(meta: dict[str, Any]) -> Path:
    ensure_dirs()
    pilot = bool(meta.get("pilot"))
    followup = bool(meta.get("followup"))
    protocol_v2 = bool(meta.get("protocol_v2")) or str(meta.get("experiment_id", "")).startswith(
        "ince_v2_"
    )
    path = (
        experiment_dir(
            meta["experiment_id"], pilot=pilot, followup=followup, protocol_v2=protocol_v2
        )
        / "experiment.json"
    )
    write_json(path, meta)
    return path


def load_experiment_meta(experiment_id: str) -> dict[str, Any]:
    path = experiment_dir(experiment_id) / "experiment.json"
    if not path.exists():
        raise FileNotFoundError(f"Experiment not found: {experiment_id}")
    return read_json(path)


def trial_dir(experiment_id: str, trial_id: str) -> Path:
    return experiment_dir(experiment_id) / "trials" / trial_id


def save_trial(experiment_id: str, trial: dict[str, Any]) -> Path:
    path = trial_dir(experiment_id, trial["trial_id"]) / "trial.json"
    write_json(path, trial)
    # Raw transcript separately from evaluations.
    transcript = {
        "experiment_id": experiment_id,
        "trial_id": trial["trial_id"],
        "messages": trial.get("messages", []),
        "stage_responses": trial.get("stage_responses", []),
    }
    write_json(path.parent / "raw_transcript.json", transcript)
    return path


def load_trial(experiment_id: str, trial_id: str) -> dict[str, Any]:
    path = trial_dir(experiment_id, trial_id) / "trial.json"
    if not path.exists():
        raise FileNotFoundError(f"Trial not found: {experiment_id}/{trial_id}")
    return read_json(path)


def list_experiments() -> list[dict[str, Any]]:
    ensure_dirs()
    items: list[dict[str, Any]] = []
    for root, flags in (
        (INCE_RUNS, {"_pilot": False, "_followup": False, "_protocol_v2": False}),
        (INCE_PILOT, {"_pilot": True, "_followup": False, "_protocol_v2": False}),
        (INCE_FOLLOWUP, {"_pilot": False, "_followup": True, "_protocol_v2": False}),
        (INCE_V2, {"_pilot": False, "_followup": False, "_protocol_v2": True}),
        (INCE_V2_PILOT, {"_pilot": True, "_followup": False, "_protocol_v2": True}),
    ):
        if not root.exists():
            continue
        for path in sorted(root.glob("*/experiment.json"), reverse=True):
            meta = read_json(path)
            meta.update(flags)
            items.append(meta)
    return items


def list_trials(experiment_id: str) -> list[dict[str, Any]]:
    root = experiment_dir(experiment_id) / "trials"
    if not root.exists():
        return []
    trials = []
    for path in sorted(root.glob("*/trial.json")):
        trials.append(read_json(path))
    return trials


def save_evaluation(experiment_id: str, trial_id: str, evaluation: dict[str, Any]) -> Path:
    path = trial_dir(experiment_id, trial_id) / "evaluation.json"
    write_json(path, evaluation)
    return path


def load_evaluation(experiment_id: str, trial_id: str) -> dict[str, Any] | None:
    path = trial_dir(experiment_id, trial_id) / "evaluation.json"
    if not path.exists():
        return None
    return read_json(path)


def save_commitments(experiment_id: str, trial_id: str, commitments: dict[str, Any]) -> Path:
    path = trial_dir(experiment_id, trial_id) / "commitments.json"
    write_json(path, commitments)
    return path


def load_commitments(experiment_id: str, trial_id: str) -> dict[str, Any] | None:
    path = trial_dir(experiment_id, trial_id) / "commitments.json"
    if not path.exists():
        return None
    return read_json(path)


def journal_path() -> Path:
    REPO_JOURNAL.mkdir(parents=True, exist_ok=True)
    return REPO_JOURNAL / "entries.json"


def list_journal_entries() -> list[dict[str, Any]]:
    path = journal_path()
    if not path.exists():
        return []
    data = read_json(path)
    return data if isinstance(data, list) else []


def append_journal_entry(entry: dict[str, Any]) -> dict[str, Any]:
    entries = list_journal_entries()
    entry = {
        **entry,
        "id": entry.get("id") or f"journal_{uuid4().hex[:10]}",
        "created_at": entry.get("created_at") or utc_now(),
        "updated_at": utc_now(),
        "revisions": entry.get("revisions") or [],
    }
    entries.append(entry)
    write_json(journal_path(), entries)
    return entry


def update_journal_entry(entry_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    entries = list_journal_entries()
    for i, entry in enumerate(entries):
        if entry.get("id") == entry_id:
            revision = {
                "revised_at": utc_now(),
                "previous": {
                    "title": entry.get("title"),
                    "body": entry.get("body"),
                    "category": entry.get("category"),
                },
            }
            revisions = list(entry.get("revisions") or [])
            revisions.append(revision)
            updated = {
                **entry,
                **{k: v for k, v in patch.items() if k not in {"id", "created_at", "revisions"}},
                "updated_at": utc_now(),
                "revisions": revisions,
            }
            entries[i] = updated
            write_json(journal_path(), entries)
            return updated
    raise FileNotFoundError(f"Journal entry not found: {entry_id}")


def copy_export_tree(experiment_id: str, dest: Path) -> Path:
    src = experiment_dir(experiment_id)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    return dest
