**Complexity: 45/100** — scope: 2 (six-tab Week 1 workspace wired to APIs); coupling: 2; risk: 1; uncertainty: 1; verification: 2

## Problem

Week 1 needs a dedicated research workspace with Overview, Philosophical Notes, Experimental Design, Experiment Runner, Results Explorer, and Philosophical Analysis. Routes may exist as placeholders, but the Week 1 structure, readings panel, and status model are not implemented.

## Goal

Deliver a fully navigable **Week 1 — Meaning and Representation** workspace with the shared weekly structure, populated Overview (topic, readings list, key concepts, research question, experiment status from real DB state), and empty-but-functional shells for Notes / Design / Runner / Results / Analysis that later PRs fill in.

## Approach

1. Week workspace layout shared for future weeks; Week 1 fully wired.
2. Overview content for Experiment 01 — Static vs. Contextual Representations of Word Meaning:
   - Research question and hypothesis text (editable until freeze; freeze handled in later issue)
   - Readings: Lycan intro; Millière & Buckner §§1–2 (arxiv link); Alammar Word2Vec; Alammar Transformer—short descriptions only; user-editable interpretation fields
3. Status derived from persisted state: Not Started / Designing / Ready / Running / Analyzing / Completed—never fake Completed.
4. Placeholder panels clearly labeled empty until data exists.

## Acceptance criteria

- [ ] `/weeks/1` (or equivalent) exposes all six sections
- [ ] Overview shows correct experiment title + research question
- [ ] Four Week 1 readings appear with links where applicable; no invented quotations
- [ ] Status reflects DB, not hardcoded “Completed”
- [ ] Notes/Design/Runner/Results/Analysis sections render without dead buttons (stub actions OK if clearly disabled with reason)

---
Created with LLM: Composer | high | Harness: Claude Code
