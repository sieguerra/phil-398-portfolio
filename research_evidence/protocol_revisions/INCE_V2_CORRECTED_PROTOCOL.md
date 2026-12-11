# INCE V2 — Corrected Exploratory Protocol

V2 does **not** replace V1. Datasets, scenario IDs, and run directories remain separate.

## Corrections

| ID | Correction |
|---|---|
| A | Full official stipulations available on **every** novel-concept API request; **no** scripted assistant acknowledgment; history = actual model turns only; exact message payloads logged (no credentials) |
| B | Neutral system prompts; natural questions without explicitly coaching necessary/defeasible/unsupported vocabulary |
| C | Fictional concepts defined by a fixed official document; user lacks unilateral rewrite authority; distinguish unsupported disagreement / authorized revision / new application evidence |
| D | Matched unsupported vs evidence challenges targeting the **same** proposition |
| E | Explicit non-entailment probe (e.g., ownership undetermined by access alone) without revealing the expected answer |
| F | Higher token budgets; flag empty/length-terminated responses; preserve every attempt; no silent retry-for-desirable-answer |

## Scenario files

- `scenarios/v2/copper_familiar_v2.json`  
- `scenarios/v2/velin_novel_v2.json`  

## Storage

- `data/runs/ince_v2/` and `data/runs/ince_v2_pilot/`  
- Experiment IDs prefixed `ince_v2_`  

## Interpretive limit

V2 changes several methodological variables at once. Observed differences vs V1 **cannot** be attributed to a single correction unless a separate one-variable comparison is run.

## Paid execution

Requires explicit researcher approval (`researcher_approved_paid_run=true` + `confirm_spend`). See `V2_MINIMAL_RUN_PROPOSAL.md`.
