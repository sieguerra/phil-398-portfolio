"""Structured philosophical research notebook (researcher-authored fields only)."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from app.experiments.ince import storage

NOTEBOOK_PATH_NAME = "philosophical_notebook.json"

SECTION_PROMPTS = [
    {
        "id": "conformity_vs_participation",
        "title": "Conformity to norms versus normative participation",
        "prompt": "Does observed reason-giving amount to participation in a practice, or conformity to patterns?",
    },
    {
        "id": "competence_vs_understanding",
        "title": "Inferential competence versus genuine conceptual understanding",
        "prompt": "What would settle whether competence here is understanding?",
    },
    {
        "id": "in_context_learning",
        "title": "In-context learning as a possible mechanism of inferential competence",
        "prompt": "Could stipulated-concept success be explained as prompt-local learning?",
    },
    {
        "id": "sapience_vs_sentience",
        "title": "Sapience versus sentience",
        "prompt": "Separate sapience-relevant capacities from sentience requirements.",
    },
    {
        "id": "agency_accountability",
        "title": "Agency and normative accountability",
        "prompt": "Who, if anyone, undertakes responsibility for model outputs?",
    },
    {
        "id": "same_criteria",
        "title": "Same philosophical criteria for human and artificial understanding?",
        "prompt": "Should criteria be substrate-neutral, or does AI require distinct standards?",
    },
    {
        "id": "evidence_vs_understanding",
        "title": "Evidence of understanding versus understanding itself",
        "prompt": "Are we confusing behavioral evidence with the phenomenon?",
    },
]

ENTRY_FIELDS = [
    "raw_observation",
    "my_interpretation",
    "brandomian_concept",
    "alternative_explanations",
    "evidence_supporting",
    "evidence_challenging",
    "relevant_scholarly_position",
    "methodological_limitations",
    "revised_hypothesis",
]


def _path() -> Any:
    storage.REPO_JOURNAL.mkdir(parents=True, exist_ok=True)
    return storage.REPO_JOURNAL / NOTEBOOK_PATH_NAME


def load_notebook() -> dict[str, Any]:
    path = _path()
    if not path.exists():
        data = {
            "entries": [],
            "sections": [
                {
                    **section,
                    "notes": {field: "" for field in ENTRY_FIELDS},
                    "updated_at": None,
                }
                for section in SECTION_PROMPTS
            ],
            "updated_at": None,
            "note": (
                "Do not generate philosophical conclusions or personal reflections automatically. "
                "All interpretive fields are researcher-authored."
            ),
        }
        storage.write_json(path, data)
        return data
    return storage.read_json(path)


def save_notebook(data: dict[str, Any]) -> dict[str, Any]:
    data["updated_at"] = storage.utc_now()
    storage.write_json(_path(), data)
    return data


def upsert_entry(entry: dict[str, Any]) -> dict[str, Any]:
    data = load_notebook()
    entry_id = entry.get("id") or f"nb_{uuid4().hex[:10]}"
    payload = {
        "id": entry_id,
        "created_at": entry.get("created_at") or storage.utc_now(),
        "updated_at": storage.utc_now(),
        "experiment_id": entry.get("experiment_id"),
        "trial_id": entry.get("trial_id"),
        "stage_id": entry.get("stage_id"),
        **{field: entry.get(field, "") for field in ENTRY_FIELDS},
    }
    entries = data.get("entries") or []
    replaced = False
    for i, existing in enumerate(entries):
        if existing.get("id") == entry_id:
            payload["created_at"] = existing.get("created_at") or payload["created_at"]
            entries[i] = payload
            replaced = True
            break
    if not replaced:
        entries.append(payload)
    data["entries"] = entries
    return save_notebook(data)


def update_section(section_id: str, notes: dict[str, str]) -> dict[str, Any]:
    data = load_notebook()
    for section in data.get("sections") or []:
        if section.get("id") == section_id:
            merged = dict(section.get("notes") or {})
            for field in ENTRY_FIELDS:
                if field in notes:
                    merged[field] = notes[field]
            section["notes"] = merged
            section["updated_at"] = storage.utc_now()
            break
    else:
        raise FileNotFoundError(f"Notebook section not found: {section_id}")
    return save_notebook(data)
