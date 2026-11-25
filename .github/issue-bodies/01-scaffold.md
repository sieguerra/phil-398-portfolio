**Complexity: 55/100** — scope: 3 (new monorepo frontend+backend+data+docs); coupling: 2 (establishes patterns all later PRs follow); risk: 2 (wrong stack choices cascade); uncertainty: 2 (must inspect local Python/Node before pinning); verification: 2 (typecheck, pytest smoke, Vite build)

## Problem

The repository currently contains only a short `README.md` and `.gitignore` on `main`. There is no application code, no installable frontend or backend, and no documented way to run a local research environment. Without a monorepo scaffold, later Week 1 experiment work has nowhere coherent to land.

## Goal

Create the **Language & Meaning Lab** monorepo skeleton so a developer can install dependencies and start frontend + backend locally, with a health check proving API ↔ client connectivity, pinned versions compatible with the inspected local toolchain, and a README covering prerequisites and startup.

## Approach

1. Inspect installed Node and Python versions; pin compatible dependency ranges in lockfiles.
2. Create approximate structure:
   - `frontend/` — React + TypeScript + Vite + Tailwind + React Router + TanStack Query + Lucide; prepare shadcn/ui path
   - `backend/` — FastAPI + Pydantic + SQLModel/SQLAlchemy + SQLite app package layout (`api`, `core`, `db`, `models`, `schemas`, `services`, `experiments`, `statistics`, `exports`)
   - `data/` — `datasets/`, `model-cache/`, `runs/`, `exports/` (gitignored contents where appropriate)
   - `docs/` — stubs for `architecture.md`, `research-methodology.md`, `experiments.md`
3. Backend: `/health` (and device probe stub listing CPU/CUDA/MPS availability without downloading models).
4. Frontend: minimal Vite app that calls `/health` and shows status.
5. Root README: overview, prerequisites, install, start commands, disk-space note for models, scientific-integrity reminder (no fabricated results).
6. Do **not** implement Week 1 experiment logic in this issue.

## Acceptance criteria

- [ ] `frontend/` builds with `npm run build` (or equivalent) under strict TypeScript
- [ ] `backend/` starts with uvicorn; `GET /health` returns OK JSON including device info fields
- [ ] Frontend can display backend health when both are running
- [ ] README documents install + start for macOS/Linux/Windows as supported by deps
- [ ] No hardcoded fake experiment results anywhere
- [ ] `.gitignore` covers `.env*`, venv, `node_modules`, model cache, run artifacts

---
Created with LLM: Composer | high | Harness: Claude Code
