# Language & Meaning Lab — Implementation Roadmap

Private PHIL 398 portfolio app: philosophy of language + reproducible LLM experiments.

Central question: *To what extent can language models acquire, represent, and use linguistic meaning through statistical and inferential relationships, and what role does the external world play in establishing reference?*

**Integrity rules:** never fabricate results; distinguish hypothesis / observation / interpretation; Week 1 is the first fully implemented experiment; Weeks 2–7 and Twin Earth start as research shells.

## Phase 1 — Project foundation

| Issue | Deliverable |
|------|-------------|
| #1 | Monorepo scaffold (Vite/React/TS + FastAPI) |
| #2 | App shell, design system, routes, themes |
| #3 | SQLite data model + freeze-safe APIs + seed metadata |
| #15 | README + architecture/methodology/experiments docs |

## Phase 2 — Week 1 research workspace

| Issue | Deliverable |
|------|-------------|
| #4 | Week 1 six-section workspace |
| #5 | Dataset library + 48-sentence seed + versioning |
| #6 | Freeze Experimental Design |
| #7 | Word2Vec + BERT preparation & caching |

## Phase 3 — Real experiment and metrics

| Issue | Deliverable |
|------|-------------|
| #8 | Experiment 01 runner (embeddings, pairs, delta) |
| #9 | Permutation test, controls A–C, pytest suite |

## Phase 4 — Research visualization

| Issue | Deliverable |
|------|-------------|
| #10 | Results Explorer (heatmap, PCA, pair inspector, charts) |

## Phase 5 — Notebook and exports

| Issue | Deliverable |
|------|-------------|
| #11 | Research notebook, reading links, timeline |
| #12 | Evidence Library + exports |

## Phase 6 — Extended portfolio

| Issue | Deliverable |
|------|-------------|
| #13 | Live Dashboard + Weeks 2–7 shells |
| #14 | Twin Earth workspace (not yet implemented) |

## Suggested PR order

`#1 → #15 (docs can parallel) → #2 → #3 → #4 → #5 → #6 → #7 → #8 → #9 → #10 → #11 → #12 → #13 → #14`
