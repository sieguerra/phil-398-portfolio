# Independent Review Report (INCE)

Repository: [sieguerra/phil-398-portfolio](https://github.com/sieguerra/phil-398-portfolio)

This report separates evidence layers. It does **not** conclude that LLMs understand or do not understand.

## 1. Verified observations

- Corpus designation: **INCE V1 — Original Exploratory Protocol (frozen)**
- Core real completed conversations: **38**
- Core recorded stage responses: **266**
- Empty responses: **49**; length-terminated: **66** (overlap 49); evaluable nonempty: **217**
- Independent-review model table reproduced: [statistics/response_availability_audit.md](statistics/response_availability_audit.md)
- Four core OpenLux experiments plus labeled synthetic/pilot runs (excluded from core counts).
- Qwen Velin interruptions replaced by DeepSeek in `ince_20261211T124029Z_f105a85a` (documented; do not attribute to Qwen).
- INCE V2 minimal follow-up executed: `ince_v2_20261211T134348Z_787a2366` — **12** conversations, **84** stage records, **0** empty / **0** length-terminated; evidence in [v2/](v2/).

Primary index: [EXPERIMENT_MANIFEST.json](EXPERIMENT_MANIFEST.json) · Professor overview: [PROFESSOR_OVERVIEW.md](PROFESSOR_OVERVIEW.md)

Transcripts: [raw_transcripts/](raw_transcripts/)

## 2. Preliminary automated assessments

- Scoring type: lexical heuristic (`lexical-heuristic-v1`), not a validated philosophical instrument.
- Automated total-score summary: `{"n": 38, "mean": 11.842105263157896, "median": 13.0, "min": 7.0, "max": 14.0}`
- **Empty responses historically received mid-scale lexical credit** (e.g. DeepSeek Velin trial_6bd559a687: 7 empty length-terminated stages → 7/14). Under revised accounting these are **unevaluable**.
- Documented evaluator failure cases (AI-assisted review, not researcher judgments): [methodology/EVALUATOR_FAILURE_CASES.md](methodology/EVALUATOR_FAILURE_CASES.md)
- Stage distributions: [statistics/descriptive_statistics.json](statistics/descriptive_statistics.json)
- Selected cases (preliminary): [selected_cases/](selected_cases/)

## 3. Possible interpretations

- High GPT/Claude automated totals may reflect guided discourse and/or lexical cue matching — not certified semantic correctness (see Cases A–D).
- Lower DeepSeek/Qwen automated totals are **substantially confounded by empty/length-terminated outputs** and must not be read as inferior conceptual understanding.
- Novel-concept results are harder to interpret because original stipulations were injected only on stage 1 (see audit).
- Behavioral competence ≠ normative participation.
- Evidence matrix for researcher use: [PHILOSOPHICAL_EVIDENCE_MATRIX.md](PHILOSOPHICAL_EVIDENCE_MATRIX.md)

## 4. Researcher-confirmed judgments

- Researcher-confirmed totals in core export: n=0
- Manual evaluations, if any, are stored separately under each trial's `evaluations.researcher_confirmed`.
- Revised semantic assessment fields: [methodology/REVISED_RESEARCHER_ASSESSMENT.md](methodology/REVISED_RESEARCHER_ASSESSMENT.md)
- This package does **not** fabricate researcher judgments.

## 5. Open philosophical questions

- Inferential competence vs genuine conceptual understanding
- In-context learning as mechanism vs mastery of inferential role
- Sapience vs sentience
- Agency and normative accountability
- Evidence of understanding vs understanding itself

## Methodological issues requiring attention

See [audit/methodological_audit.md](audit/methodological_audit.md).

### Novel-concept context preservation

The runner includes scenario.preamble (stipulations) and a scripted assistant acknowledgment only on the first API call when history is empty. Subsequent stages receive system prompt + prior stage turns + current prompt, without re-sending the original stipulation block.

### Scripted acknowledgment

Runner-inserted assistant acknowledgment is not model-generated.

### Lexical scoring / guided prompts / challenge comparability

Documented in the audit JSON.

## Corrected protocol (V2)

Implemented separately from V1: [protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md](protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md)  
Minimal paid follow-up proposal (not run): [protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md](protocol_revisions/V2_MINIMAL_RUN_PROPOSAL.md)

## Machine-readable package

[INDEPENDENT_REVIEW_PACKAGE.json](INDEPENDENT_REVIEW_PACKAGE.json)

## Timeline / development

[EXPERIMENT_TIMELINE.md](EXPERIMENT_TIMELINE.md) · [RESEARCH_DEVELOPMENT.md](RESEARCH_DEVELOPMENT.md)

## Final freeze

[CORPUS_FREEZE.md](CORPUS_FREEZE.md) · [methodology/FINAL_LIMITATIONS.md](methodology/FINAL_LIMITATIONS.md) · [methodology/FINAL_INDEPENDENT_REVIEW_OBSERVATIONS.md](methodology/FINAL_INDEPENDENT_REVIEW_OBSERVATIONS.md)

Technical development and data collection are frozen. Philosophical interpretation remains with the researcher.
