**Complexity: 65/100** — scope: 3; coupling: 2; risk: 2 (bad seed sentences undermine experiment); uncertainty: 2; verification: 3 (validation tests + 48-count)

## Problem

Experiment 01 requires a curated ambiguous-word dataset (bank/bat/crane × 2 senses × 8 sentences = 48), plus pilot and challenge sets, versioning, validation, and import/export. None of this exists yet.

## Goal

Ship Dataset Library + Week 1 dataset tooling: interactive table, CRUD, search/filter, duplicate detection, sense-label management, validation, JSON/CSV import/export, version history, and clear separation of **pilot / main / challenge** datasets. Seed the primary 48-sentence main dataset with quality sentences (varied constructions; one target occurrence each).

## Approach

1. Seed main dataset version with 48 sentences meeting quality rules; each record: id, target word, sentence, sense label, dataset version, notes, inclusion status.
2. Optional empty or small challenge dataset scaffold (underspecified/misleading contexts)—no forced ground truth on genuinely ambiguous items.
3. Pilot dataset support kept separate from main frozen outcomes.
4. UI: table, edit/add/delete, validation report (exactly one target occurrence, sense consistency, pair-count prerequisites).
5. API: list/create/update/delete sentences; create dataset version; import/export JSON/CSV; validate endpoint.
6. Duplicate detection on sentence text within a version.

## Acceptance criteria

- [ ] Fresh install shows exactly 48 included main-set sentences (3×2×8)
- [ ] Each sentence contains exactly one occurrence of its target word (validated)
- [ ] Edit/add/delete + export/import round-trip works
- [ ] Pilot, main, and challenge sets are distinct in UI and API
- [ ] Version history retains prior versions when a new version is created
- [ ] Tests cover validation, sense consistency, and 48-count seed

---
Created with LLM: Composer | high | Harness: Claude Code
