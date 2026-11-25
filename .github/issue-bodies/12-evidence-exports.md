**Complexity: 55/100** — scope: 3; coupling: 2; risk: 1; uncertainty: 1; verification: 2

## Problem

PHIL 398 evaluation uses nine rubric skills across Conceptual Mastery, Philosophical Inquiry, and Self-Regulated Learning. The app needs an Evidence Library (manual tagging, no auto-grades) and exports (Markdown, CSV, JSON, PNG/SVG figures, print-friendly summary) for handwritten portfolio prep. None exist.

## Goal

Deliver Evidence Library + export pipeline so the user can tag selected artifacts with rubric skills and export reproducible experiment evidence without the app inventing reflections or awarding Exceeds.

## Approach

1. Evidence items link to notes, designs, results, figures, unexpected cases, revisions, arguments.
2. Manual tags for skills 1–9; user writes why the item demonstrates the skill.
3. Exports: MD notes; CSV metrics; JSON full run; figure PNG/SVG; print summary with fixed 10 sections—leave reflection fields blank/user-authored only.
4. Never auto-generate philosophical conclusions.

## Acceptance criteria

- [ ] User can save evidence, tag skills, add justification
- [ ] No automatic grade/Exceeds claims
- [ ] Exports produce MD/CSV/JSON for a completed run
- [ ] At least one figure export path works from results charts
- [ ] Print-friendly summary includes structure 1–10 without fabricating reflections
- [ ] Export tests for JSON/CSV schema stability

---
Created with LLM: Composer | high | Harness: Claude Code
