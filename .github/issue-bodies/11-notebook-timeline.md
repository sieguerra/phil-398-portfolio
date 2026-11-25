**Complexity: 55/100** — scope: 3; coupling: 2; risk: 2 (must not overwrite frozen hypothesis); uncertainty: 1; verification: 2

## Problem

The portfolio needs a research notebook (before/after experiment sections), reading-connection panel with claim-type distinctions, and a chronological research timeline of events. These tools are missing.

## Goal

Implement Markdown (or rich-text) notebook persistence, reading links without invented quotations, and a Research Timeline fed by `ResearchEvent` records.

## Approach

1. Notebook sections Before (motivation, RQ, hypothesis, assumptions, methodology, expected findings, what would challenge expectations) and After (observations, numbers, unexpected, interpretation, alternatives, implications, limits, changes in thinking, follow-ups).
2. Frozen hypothesis fields immutable; later reflections append, never overwrite original.
3. Reading connections: author, reading, concept, quotation (user-entered only), page, commentary; type tags: author's claim / paraphrase / direct quotation / objection / empirical observation / philosophical interpretation.
4. Timeline events: study created, hypothesis recorded, dataset edited, design frozen, model prepared, experiment started/completed/failed, observation added, methodology revised, follow-up created—with timestamps.
5. Global Research Notebook + per-week entry points.

## Acceptance criteria

- [ ] Notes persist across restart
- [ ] Frozen hypothesis cannot be edited in place
- [ ] Reading panel requires user-supplied quotations (no invented quotes seeded)
- [ ] Timeline lists real events in chronological order
- [ ] Frontend tests or checklist for notebook save + freeze lock

---
Created with LLM: Composer | high | Harness: Claude Code
