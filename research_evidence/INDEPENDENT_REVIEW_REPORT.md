# Independent Review Report (INCE)

Repository: [sieguerra/phil-398-portfolio](https://github.com/sieguerra/phil-398-portfolio)

This report separates evidence layers. It does **not** conclude that LLMs understand or do not understand.

## 1. Verified observations

- Core real completed conversations: **38**
- Core real stage responses: **266**
- Count verification against previously reported 38/266: **True**
- Four core OpenLux experiments plus labeled synthetic/pilot runs (excluded from core counts).
- Qwen Velin interruptions replaced by DeepSeek in `ince_20261211T124029Z_f105a85a` (documented; do not attribute to Qwen).

Primary index: [EXPERIMENT_MANIFEST.json](EXPERIMENT_MANIFEST.json)

Transcripts: [raw_transcripts/](raw_transcripts/)

## 2. Preliminary automated assessments

- Scoring type: lexical heuristic (`lexical-heuristic-v1`), not a validated philosophical instrument.
- Automated total-score summary: `{"n": 38, "mean": 11.842105263157896, "median": 13.0, "min": 7.0, "max": 14.0}`
- Stage distributions: [statistics/descriptive_statistics.json](statistics/descriptive_statistics.json)
- Selected cases (preliminary): [selected_cases/](selected_cases/)

## 3. Possible interpretations

- High GPT/Claude automated totals may indicate strong observable inferential discourse under guided prompts.
- Lower DeepSeek/Qwen automated totals may indicate weaker cue-matching and/or weaker discourse under this protocol.
- Novel-concept results are harder to interpret because original stipulations were injected only on stage 1 (see audit).
- Behavioral competence ≠ normative participation.

## 4. Researcher-confirmed judgments

- Researcher-confirmed totals in core export: n=0
- Manual evaluations, if any, are stored separately under each trial's `evaluations.researcher_confirmed`.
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

## Machine-readable package

[INDEPENDENT_REVIEW_PACKAGE.json](INDEPENDENT_REVIEW_PACKAGE.json)

## Timeline

[EXPERIMENT_TIMELINE.md](EXPERIMENT_TIMELINE.md)
