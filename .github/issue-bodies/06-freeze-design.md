**Complexity: 55/100** — scope: 2; coupling: 3 (locks hypothesis for notebook + runner); risk: 3 (scientific integrity: immutability); uncertainty: 1; verification: 2

## Problem

Before primary Experiment 01 runs, the study design must be freezable as an immutable snapshot (question, hypothesis, dataset hash, models, BERT layer 8, similarity metric, analysis plan, seed, timestamp). Without freeze, later edits can silently invalidate preregistration and overwrite original hypotheses.

## Goal

Implement **Freeze Experimental Design**: create an immutable `ExperimentDesignVersion` snapshot with checksummed dataset reference; subsequent dataset/design edits create new versions; original remains reopenable; UI clearly shows frozen vs drafting state.

## Approach

1. Freeze action gathers: research question, hypothesis, dataset version id + content hash, model identifiers/configs, primary BERT layer (8), cosine similarity, statistical plan, random seed, timestamp.
2. Persist immutable row; UI disables editing of frozen fields; “revise design” clones to a new draft version.
3. Emit `ResearchEvent` (design frozen).
4. Pre-experiment notebook hypothesis section becomes read-only for that version.
5. Runner may only start primary analysis against a frozen design (or explicitly labeled exploratory—but primary path requires freeze).

## Acceptance criteria

- [ ] Freeze stores snapshot that still loads after dataset edits
- [ ] Editing dataset after freeze does not mutate frozen snapshot fields/hash
- [ ] New study version required for post-freeze design changes
- [ ] API rejects overwrite of frozen version
- [ ] Research timeline shows freeze event
- [ ] Test: freeze → edit dataset → frozen hash unchanged

---
Created with LLM: Composer | high | Harness: Claude Code
