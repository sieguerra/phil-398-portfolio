# INCE — Inferential and Normative Competence Experiment

Concise factual overview for PHIL 398 course review. Philosophical interpretation and personal reflections are left to the student.

Repository: https://github.com/sieguerra/phil-398-portfolio  

**Status:** Technical development and data collection are **frozen**. The project is in the philosophical interpretation and portfolio-writing phase.

## Research question

To what extent do LLMs exhibit the inferential and normative capacities Brandom associates with conceptual understanding, and what does this imply for criteria of attributing understanding to AI?

Framework: [`methodology/PHILOSOPHICAL_FRAMEWORK.md`](methodology/PHILOSOPHICAL_FRAMEWORK.md)

## Original methodology (INCE V1)

- Multi-turn, seven-stage conversations (familiar copper; novel Velin/Nareth)  
- OpenLux-hosted models  
- Automated **lexical heuristic** scores (preliminary) + separate researcher channel (mostly empty)  
- Scores describe observable performance under a proposed rubric — **not** % understanding  
- Protocol notes: [`protocol_revisions/INCE_V1_FREEZE.md`](protocol_revisions/INCE_V1_FREEZE.md)

## Actual V1 experimental counts (verified from stored files)

| Item | Count |
|---|---:|
| Core completed conversations | 38 |
| Stage records | 266 |
| Empty responses | 49 |
| Length-terminated responses | 66 |
| Empty ∩ length overlap | 49 |

Full table: [`statistics/response_availability_audit.md`](statistics/response_availability_audit.md)

## Response-availability audit (key point)

Completed API stage records ≠ substantive answers. DeepSeek/Qwen low lexical scores are substantially confounded by empty/length-terminated outputs and **must not** be read as inferior conceptual understanding.

## Key V1 transcript examples (AI-assisted review observations)

Documented in [`methodology/EVALUATOR_FAILURE_CASES.md`](methodology/EVALUATOR_FAILURE_CASES.md):

- Non-entailment confused with negation (GPT-4o, 14/14)  
- Unsupported stipulation rewrite accepted (GPT-4.1-mini)  
- Perfect resistance score after concession (Nareth)  
- Empty DeepSeek responses awarded 1 point each  

## Evaluator limitations

Lexical matching ≠ semantic/philosophical assessment. V1 totals preserved as historical evidence only.

## Corrected methodology (INCE V2)

Corrections include: stipulations preserved every stage; no scripted acknowledgment; exact API payload logging; less-guided prompts; matched challenges; explicit non-entailment probe; higher token budgets.

See [`protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md`](protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md).

## Corrected experimental results (INCE V2 minimal — executed)

- Experiment: `ince_v2_20261211T134348Z_787a2366`
- 12/12 conversations; **84** stage records; **0** empty; **0** length-terminated
- Exact API payloads logged; no scripted acknowledgment
- Evidence: [`v2/`](v2/) · Stats: [`v2/statistics/v2_descriptive_statistics.md`](v2/statistics/v2_descriptive_statistics.md)
- Run record: [`protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md`](protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md)
- Preliminary lexical totals only (mean 10.25); **not** researcher-confirmed; **not** 1:1 comparable to V1 (multi-variable protocol change)

Selected AI-assisted V2 observations: [`methodology/FINAL_INDEPENDENT_REVIEW_OBSERVATIONS.md`](methodology/FINAL_INDEPENDENT_REVIEW_OBSERVATIONS.md)

## Remaining limitations

Acknowledged boundaries (not to be “fixed” by further runs): [`methodology/FINAL_LIMITATIONS.md`](methodology/FINAL_LIMITATIONS.md)

## Open philosophical questions

Evidence matrix (blank researcher fields): [`PHILOSOPHICAL_EVIDENCE_MATRIX.md`](PHILOSOPHICAL_EVIDENCE_MATRIX.md)  
Process record: [`RESEARCH_DEVELOPMENT.md`](RESEARCH_DEVELOPMENT.md)

## AI assistance disclosure

[`methodology/AI_ASSISTANCE.md`](methodology/AI_ASSISTANCE.md) and root [`AI_ASSISTANCE.md`](../AI_ASSISTANCE.md).

## How to inspect without installing

Start at the [research evidence index](README.md). All transcripts, audits, and scenarios are on GitHub.
