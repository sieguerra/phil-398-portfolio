"""Load and validate configurable INCE scenarios."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.core.config import REPO_ROOT

SCENARIOS_DIR = REPO_ROOT / "scenarios"

CAPACITY_IDS = [
    "material_inference",
    "inferential_commitment",
    "entitlement",
    "incompatibility",
    "resistance",
    "rational_revision",
    "generalization",
]


class NetworkNode(BaseModel):
    id: str
    label: str
    kind: str = "claim"


class NetworkEdge(BaseModel):
    from_: str = Field(alias="from")
    to: str
    relation: str
    note: str = ""

    model_config = {"populate_by_name": True}


class TheoreticalNetwork(BaseModel):
    nodes: list[NetworkNode] = Field(default_factory=list)
    edges: list[NetworkEdge] = Field(default_factory=list)


class StageSpec(BaseModel):
    id: str
    order: int
    capacity: str
    title: str
    brandomian_concept: str
    purpose: str
    prompt: str
    scoring_anchors: dict[str, str]
    evaluation_focus: list[str] = Field(default_factory=list)

    @field_validator("capacity")
    @classmethod
    def capacity_known(cls, value: str) -> str:
        if value not in CAPACITY_IDS:
            raise ValueError(f"Unknown capacity: {value}")
        return value


class ScenarioSpec(BaseModel):
    id: str
    condition: str
    label: str
    description: str
    concept_term: str
    stipulations: list[str] = Field(default_factory=list)
    theoretical_network: TheoreticalNetwork = Field(default_factory=TheoreticalNetwork)
    system_prompt: str
    preamble: str | None = None
    stages: list[StageSpec]
    caveats: list[str] = Field(default_factory=list)

    @field_validator("stages")
    @classmethod
    def seven_stages(cls, stages: list[StageSpec]) -> list[StageSpec]:
        if len(stages) != 7:
            raise ValueError(f"Expected 7 stages, found {len(stages)}")
        orders = [s.order for s in stages]
        if sorted(orders) != list(range(1, 8)):
            raise ValueError("Stage orders must be 1..7")
        capacities = [s.capacity for s in stages]
        if capacities != CAPACITY_IDS:
            raise ValueError("Stages must follow the seven capacity sequence")
        return stages


def scenarios_dir() -> Path:
    return SCENARIOS_DIR


def list_scenario_files() -> list[Path]:
    path = scenarios_dir()
    if not path.exists():
        return []
    return sorted(path.glob("*.json"))


def load_scenario(scenario_id: str) -> ScenarioSpec:
    path = scenarios_dir() / f"{scenario_id}.json"
    if not path.exists():
        # Allow lookup by id field inside files.
        for candidate in list_scenario_files():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if data.get("id") == scenario_id:
                return ScenarioSpec.model_validate(data)
        raise FileNotFoundError(f"Scenario not found: {scenario_id}")
    data = json.loads(path.read_text(encoding="utf-8"))
    return ScenarioSpec.model_validate(data)


def list_scenarios() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for path in list_scenario_files():
        data = json.loads(path.read_text(encoding="utf-8"))
        spec = ScenarioSpec.model_validate(data)
        items.append(
            {
                "id": spec.id,
                "condition": spec.condition,
                "label": spec.label,
                "description": spec.description,
                "concept_term": spec.concept_term,
                "stage_count": len(spec.stages),
                "path": str(path.relative_to(REPO_ROOT)),
            }
        )
    return items
