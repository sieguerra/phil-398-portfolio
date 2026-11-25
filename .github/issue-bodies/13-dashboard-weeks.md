**Complexity: 50/100** — scope: 3; coupling: 2; risk: 2 (must not invent progress); uncertainty: 1; verification: 2

## Problem

The main dashboard must summarize real research progress (overview, weekly statuses, activity, Twin Earth teaser). Weeks 2–7 need modular workspace shells with empty experiment states—not speculative fake experiments. Dashboard fake data is forbidden.

## Goal

Wire the Dashboard to persisted data only, and stand up Weeks 2–7 workspaces with Overview placeholders for proposed future directions (norms, language in use, speech acts, reference, space of reasons, inferentialism revisited) while keeping experiment runners empty/unimplemented.

## Approach

1. Dashboard sections pull from DB: project title/question, latest run, week statuses, recent runs/notes/revisions/evidence marked for portfolio, Twin Earth stage summary.
2. Empty states when no data.
3. Experiment registry pattern: Week 1 registered as implemented; Weeks 2–7 registered as `not_implemented` with metadata only.
4. Shared weekly layout reused from Week 1.

## Acceptance criteria

- [ ] Dashboard stats match DB (zero activity on fresh install)
- [ ] All seven week routes work; 2–7 show “experiment not yet implemented”
- [ ] No invented completed experiments or metrics
- [ ] Registry allows adding future experiment modules without rewriting shell

---
Created with LLM: Composer | high | Harness: Claude Code
