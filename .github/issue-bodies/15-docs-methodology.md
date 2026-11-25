**Complexity: 30/100** — scope: 2; coupling: 1; risk: 1; uncertainty: 1; verification: 1

## Problem

Operators and future-you need README depth plus `docs/research-methodology.md`, `docs/architecture.md`, and `docs/experiments.md` explaining how to run Week 1, interpret delta, and avoid overclaiming. Documentation is currently a two-line README.

## Goal

Write accurate documentation covering setup, model prep, freeze/run/export workflow, metric interpretation, confounds, statistical and philosophical limitations, architecture overview, and troubleshooting—without claiming unimplemented features work.

## Approach

1. Expand root README per spec Part XIV §47.
2. Research-methodology doc: RQ, hypothesis, models, dataset, variables, primary metric, controls, confounds, statistical limits (non-independence), philosophical limits (behavior ≠ understanding/reference).
3. Architecture doc: monorepo layout, freeze immutability, job runner, file-backed vectors.
4. Experiments doc: Experiment 01 details + registry for future weeks.
5. Keep docs synchronized with what is actually implemented; mark TBD explicitly.

## Acceptance criteria

- [ ] README alone suffices to install, start, prepare models, freeze, run Week 1, export
- [ ] Methodology doc includes limitations and “do not treat positive delta as understanding”
- [ ] Architecture matches repo structure
- [ ] No documentation of fake demo results as real

---
Created with LLM: Composer | high | Harness: Claude Code
