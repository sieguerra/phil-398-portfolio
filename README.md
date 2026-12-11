# Language & Meaning Lab — PHIL 398

Local academic research application for **PHIL 398: LLMs and Philosophy of Language** (Duke Kunshan University).

## Primary experiment

**From Pattern Recognition to Conceptual Understanding: A Brandomian Investigation of Large Language Models**

**INCE** — Inferential and Normative Competence Experiment

Central question: *To what extent do LLMs exhibit the inferential and normative capacities that Brandom associates with conceptual understanding, and what does this imply about the criteria by which we attribute understanding to artificial intelligence?*

Scores summarize **observable inferential and normative-response performance**. They are not a percentage of genuine understanding. The project remains philosophically neutral on whether LLMs genuinely understand language.

Earlier Week 1 embedding work (Word2Vec vs BERT sense similarity) remains available as developmental evidence.

## Research Evidence and Independent Verification

Sanitized, publicly reviewable experimental evidence is published under [`research_evidence/`](research_evidence/) so reviewers can inspect the study **without running the app or accessing a local machine**.

| Resource | Link |
|------|------|
| Evidence index | [`research_evidence/README.md`](research_evidence/README.md) |
| Professor overview | [`research_evidence/PROFESSOR_OVERVIEW.md`](research_evidence/PROFESSOR_OVERVIEW.md) |
| Independent review report | [`research_evidence/INDEPENDENT_REVIEW_REPORT.md`](research_evidence/INDEPENDENT_REVIEW_REPORT.md) |
| Machine-readable review package | [`research_evidence/INDEPENDENT_REVIEW_PACKAGE.json`](research_evidence/INDEPENDENT_REVIEW_PACKAGE.json) |
| Complete experimental transcripts | [`research_evidence/raw_transcripts/`](research_evidence/raw_transcripts/) |
| Response-availability audit | [`research_evidence/statistics/response_availability_audit.md`](research_evidence/statistics/response_availability_audit.md) |
| Evaluator failure cases | [`research_evidence/methodology/EVALUATOR_FAILURE_CASES.md`](research_evidence/methodology/EVALUATOR_FAILURE_CASES.md) |
| Scoring methodology | [`research_evidence/methodology/SCORING_ALGORITHM.md`](research_evidence/methodology/SCORING_ALGORITHM.md) |
| Revised researcher assessment | [`research_evidence/methodology/REVISED_RESEARCHER_ASSESSMENT.md`](research_evidence/methodology/REVISED_RESEARCHER_ASSESSMENT.md) |
| Descriptive results | [`research_evidence/statistics/`](research_evidence/statistics/) |
| Methodological audit | [`research_evidence/audit/methodological_audit.md`](research_evidence/audit/methodological_audit.md) |
| V1 freeze / V2 protocol | [`research_evidence/protocol_revisions/`](research_evidence/protocol_revisions/) |
| Philosophical evidence matrix | [`research_evidence/PHILOSOPHICAL_EVIDENCE_MATRIX.md`](research_evidence/PHILOSOPHICAL_EVIDENCE_MATRIX.md) |
| Research development record | [`research_evidence/RESEARCH_DEVELOPMENT.md`](research_evidence/RESEARCH_DEVELOPMENT.md) |
| Selected transcripts | [`research_evidence/selected_cases/`](research_evidence/selected_cases/) |

**INCE V1 (frozen):** 38 completed conversations, 266 stage records (49 empty; 66 length-terminated). Lexical scores are historical heuristics only.

**INCE V2 (minimal follow-up executed):** 12 conversations / 84 nonempty stage responses — [`research_evidence/v2/`](research_evidence/v2/) ([run notes](research_evidence/protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md)).

API keys, `.env` files, model caches, and local run directories remain gitignored. Only sanitized exports are committed.

## Stack

| Layer | Technology |
|------|------------|
| Frontend | React, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query, Recharts |
| Backend | Python, FastAPI, Pydantic, httpx |
| Providers | Mock, OpenAI-compatible, Anthropic |

Tested toolchain: **Node 20**, **Python 3.12**.

## Setup

```bash
# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

Configure providers via **Settings** in the UI and/or environment variables. See `.env.example` (never commit real keys).

```bash
export OPENAI_API_KEY=...
export OPENAI_BASE_URL=https://api.openai.com/v1
# optional
export ANTHROPIC_API_KEY=...
```

## Run locally

Terminal 1 — API:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2 — UI:

```bash
cd frontend
npm run dev
```

Open http://127.0.0.1:5173 — use **INCE (Brandom)** in the sidebar (`/ince`).

## Current priority: validation & interpretation

Large-scale data collection for the core corpus is complete (38 conversations / 266 responses). Use:

1. **`/ince/evaluate`** — blinded manual scoring (researcher channel ≠ automated scores)
2. **`/ince/explorer`** — qualitative transcript filters + side-by-side comparison
3. **`/ince/audit`** — methodological audit (including Qwen→DeepSeek replacements)
4. **`/ince/stage-analysis`** — descriptive stage distributions (no significance testing)
5. **`/ince/notebook`** — blank philosophical research fields (not auto-filled)
6. **`/ince/followup`** — optional unguided condition (paid runs need your explicit approval)
7. **`/ince/professor-export`** — concise evidence packet for course review

## Conducting experiments

1. **Pilot (recommended first):** `/ince/runner` → Mock providers → Pilot checked → Run sync.
2. **Full run:** Configure two model slots, trials=3, both scenarios, confirm spend for paid APIs.
3. **Score:** `/ince/evaluate` (preferred) or `/ince/results` → assign 0/1/2 or leave unevaluated/ambiguous (blank ≠ 0).
4. **Export:** Professor export or Results → Export JSON/CSV/Markdown (`data/exports/ince/`).

Details: `EXPERIMENTAL_PROTOCOL.md`, `METHODOLOGY.md`, `EVALUATION_RUBRIC.md`.

## Verify

```bash
cd backend && source .venv/bin/activate && pytest
cd ../frontend && npm run build
```

## Project layout

```
frontend/                 Research UI (Week 1 + INCE)
backend/app/              FastAPI, providers, INCE runner, evaluation
scenarios/                Copper + Velin (extensible)
philosophy/               Framework & qualitative prompts
research_journal/         Journal entries (API-backed)
documentation/            Doc index
data/runs/ince[_pilot]/ Local experiment artifacts (gitignored)
docs/                     Earlier lab roadmap
```

## Documentation

- `PHILOSOPHICAL_FRAMEWORK.md`
- `METHODOLOGY.md`
- `EVALUATION_RUBRIC.md`
- `LIMITATIONS.md`
- `EXPERIMENTAL_PROTOCOL.md`
- `REFERENCES.md` (verify sources; no fabricated quotations)
- `AI_ASSISTANCE.md`
- `CHANGELOG.md`

## Scientific / philosophical integrity

- Distinguish hypotheses, observations, and interpretations.
- Preserve failures, revisions, and contradictory results.
- Do not treat correct linguistic behavior as automatic proof of understanding.
- Software assists investigation; it does not replace philosophical thinking.
