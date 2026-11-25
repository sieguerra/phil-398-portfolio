**Complexity: 85/100** — scope: 4; coupling: 3; risk: 3 (scientific integrity of real metrics); uncertainty: 3; verification: 4

## Problem

The core Experiment 01 pipeline—validate study, load models, extract embeddings, compute within/between-sense pairwise cosine similarities, aggregate per-word delta, persist runs—does not exist. Fake or random metrics are forbidden.

## Goal

Deliver a background job runner that executes Experiment 01 for real, polls progress from the frontend, persists complete runs (or failure status), and computes:

- Within-sense / between-sense pair counts (expect 56 / 64 unique pairs per word with 8 sentences/sense)
- Mean within, mean between, Delta = within − between
- Macro-average of per-word deltas (equal weight per target word)
- Individual pairwise values saved for explorer

## Approach

1. Job queue suitable for local use (thread/process + DB progress fields or SSE); frontend remains responsive.
2. Steps with progress: validate → confirm models → load → Word2Vec extract → BERT extract → pairwise → aggregate → persist → timeline event → dashboard-updatable state.
3. Exclude self-pairs, reverse duplicates, cross-target pairs from primary metric.
4. Critical limitation documented in run metadata: Word2Vec vs BERT does not isolate contextualization causally.
5. On failure: status=failed, error message preserved; never mark complete without successful persist.
6. Reopen exact run by ID.

## Acceptance criteria

- [ ] End-to-end run produces real cosine similarities (not random/mock)
- [ ] Pair counts validated (56 within, 64 between per word at 8+8)
- [ ] Macro-average delta equals mean of three per-word deltas
- [ ] Failed runs stay failed with message
- [ ] Completed runs reload after app restart
- [ ] Progress visible in UI while running
- [ ] Tests for cosine, pair counting, within/between classification, delta aggregation using synthetic vectors

---
Created with LLM: Composer | high | Harness: Claude Code
