# Language & Meaning Lab

Local academic research application for **PHIL 398: Language, Meaning, and LLMs**.

Investigate philosophical questions about language, meaning, inference, and representation through **reproducible** computational experiments with language models. Results are computed on your machine. The app must never fabricate experimental outcomes.

## Central research question

> To what extent can language models acquire, represent, and use linguistic meaning through statistical and inferential relationships, and what role does the external world play in establishing reference?

## Stack

| Layer | Technology |
|------|------------|
| Frontend | React, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query |
| Backend | Python, FastAPI, Pydantic, SQLModel, SQLite |
| ML (later) | PyTorch, Hugging Face Transformers, Gensim |

Tested toolchain for this scaffold: **Node 20**, **Python 3.12**.

## Prerequisites

- Node.js 20+ and npm
- Python 3.12+
- ~disk space for models later: Word2Vec/text8 cache is modest; `bert-base-uncased` is on the order of **~500MB+** once prepared (not downloaded at scaffold time)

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

Open http://127.0.0.1:5173 — the home page shows live `/api/health` status (device probe included). Models are **not** downloaded until an explicit preparation action (future Week 1 work).

## Verify

```bash
# Backend tests
cd backend && source .venv/bin/activate && pytest

# Frontend production build
cd frontend && npm run build
```

## Project layout

```
frontend/          Research UI
backend/app/       FastAPI application
data/              Local datasets, model-cache, runs, exports
docs/              Architecture, methodology, experiments, roadmap
```

## Scientific integrity

- Distinguish hypotheses, observations, and philosophical interpretations.
- Preserve failures and revisions.
- Do not treat correct linguistic behavior as automatic proof of understanding or reference.

## Status

Scaffold complete (issue #1). Week 1 Experiment 01 and portfolio features follow `docs/ROADMAP.md`.
