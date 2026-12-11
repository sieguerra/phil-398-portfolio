# Experiment summary

**INCE** — Inferential and Normative Competence Experiment  
Technical development and data collection are frozen. See [`CORPUS_FREEZE.md`](CORPUS_FREEZE.md).

## Corpus designation

**INCE V1 — Original Exploratory Protocol** is frozen. See `protocol_revisions/INCE_V1_FREEZE.md`.

## Verified observations (from stored files)

- Core real completed conversations: **38**
- Core recorded stage responses: **266**
- Empty responses: **49**
- Length-terminated responses: **66** (overlap with empty: **49**; nonempty truncated: **17**)
- Evaluable (nonempty) stage responses: **217**
- Unevaluable (empty) stage responses: **49**
- Count check vs previously reported 38/266: **True**
- Independent-review model table reproduced: **True** (`statistics/response_availability_audit.md`)

## Preliminary automated assessments (lexical only)

- Automated total-score mean (core, historical lexical): ~11.84
- Researcher-confirmed totals available: n=0
- **Warning:** Empty responses were historically awarded mid-scale lexical points (e.g. DeepSeek 7/14 with seven empty stages). Under revised accounting those stages are **unevaluable**, not philosophical scores.
- DeepSeek/Qwen low lexical totals are substantially confounded by token-budget/empty outputs — **not** evidence of inferior conceptual understanding.

## INCE V2 (minimal follow-up — executed)

- Experiment: `ince_v2_20261211T134348Z_787a2366`
- 12 conversations / 84 stage responses / 0 empty / 0 length-terminated
- Exact payloads verified; no scripted ack
- Evidence folder: `v2/`
- Details: `protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md`

## Do not conclude

These data do not establish that LLMs understand or do not understand language.

## Key methodological issues (V1)

1. Novel-concept preamble + scripted acknowledgment only on first API call.
2. Lexical heuristic ≠ semantic assessment (see `methodology/EVALUATOR_FAILURE_CASES.md`).
3. Guided prompting; unmatched challenge propositions; authority ambiguity over fictional concepts.
4. Completed stage records ≠ substantive evaluable answers.
