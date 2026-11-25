**Complexity: 70/100** — scope: 4 (many entities + typed API surface); coupling: 3 (every feature depends on schema); risk: 3 (wrong freeze/immutability model breaks scientific integrity); uncertainty: 2; verification: 3 (schema/API tests)

## Problem

There is no persistence layer for research projects, weeks, datasets, frozen designs, runs, notes, evidence, or timeline events. Without typed SQLModel entities and FastAPI routes, the UI cannot store real research state locally in SQLite.

## Goal

Implement the core data model and API skeleton so Week 1 and portfolio features can create, read, and protect research records—especially **immutable frozen designs** and versioned datasets—using local SQLite.

## Approach

Implement entities (adapt names as needed, preserve semantics):

- ResearchProject, Week, Reading, Concept, PhilosophicalNote
- ExperimentDefinition, ExperimentDesignVersion (immutable once frozen)
- Dataset, DatasetVersion, TestSentence
- ModelConfiguration, ExperimentRun, RunMetric, PairwiseSimilarity
- Observation, Revision, EvidenceItem, ResearchEvent

Rules:
- Foreign keys + timestamps on all mutable entities
- Large vectors/matrices stored as versioned files under `data/runs/` with DB refs + content hashes—not giant DB text blobs
- Prevent accidental overwrite of frozen design versions (API returns 409/422)
- Seed Week 1–7 metadata rows and Week 1 readings list (metadata only; no invented quotations)
- Typed Pydantic request/response schemas; useful validation errors
- Endpoints for health, weeks, experiment definitions, datasets (CRUD stubs), runs (list), notes, evidence, events—full behavior filled by later issues where noted

## Acceptance criteria

- [ ] SQLite DB initializes on startup; tables exist for listed entities
- [ ] Seed includes seven weeks + Week 1 reading references (Lycan; Millière & Buckner; Alammar word2vec; Alammar transformer) without invented quotes/page claims
- [ ] Creating a frozen `ExperimentDesignVersion` cannot be silently overwritten
- [ ] Vector/matrix storage convention documented and stubbed (file path + hash fields)
- [ ] OpenAPI/schema types compile; basic pytest for freeze immutability + seed

---
Created with LLM: Composer | high | Harness: Claude Code
