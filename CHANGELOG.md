# Changelog

## 2026-03-11 — Final cleanup and research freeze

### Changed

- Corrected outdated V2 “not executed” wording in professor overview and protocol index
- Added corpus freeze declaration, final limitations, and final AI-assisted V2 review observations
- Reorganized `research_evidence/README.md` as portfolio reading index with GitHub-ready links
- Declared technical development and data collection frozen (philosophical writing phase)

### Notes

- No new experiments, features, or V3 protocol
- V1 and V2 corpora remain separate; transcripts unmodified

## 2026-03-11 — INCE V2 minimal paid follow-up executed

### Added

- Experiment `ince_v2_20261211T134348Z_787a2366`: 12/12 conversations, 84 stage records
- Public sanitized export under `research_evidence/v2/`
- Verified: 0 empty, 0 length-terminated; exact API payloads logged; no scripted ack

### Notes

- Preliminary lexical scores only (not researcher-confirmed)
- Multi-variable vs V1 — do not attribute differences to a single correction
- V1 corpus remains frozen and unmodified

## 2026-03-11 — INCE V1 freeze + V2 methodological revision

### Added

- Response-availability accounting (empty / length-terminated / evaluable / unevaluable / incomplete)
- `research_evidence/statistics/response_availability_audit.*` reproducing independent-review model table
- Evaluator failure cases A–E (AI-assisted review observations)
- Revised researcher-assessment framework (semantic fields; separate from lexical V1)
- INCE V2 corrected protocol runner (stipulation preservation, no scripted ack, payload logging)
- Scenarios `copper_familiar_v2`, `velin_novel_v2`
- Separate `ince_v2` / `ince_v2_pilot` storage roots
- Philosophical evidence matrix, research development record, professor overview
- Minimal V2 run proposal (awaiting paid approval)
- Regression tests for empty scoring, V1/V2 message building, corpus separation

### Preserved

- Full V1 corpus (38/266) and original lexical evaluations unmodified

### Notes

- No new paid experiments in this update
- DeepSeek/Qwen lexical lows treated as token-budget confounded, not conceptual ranking

## 2026-03-11 — Public research evidence package

### Added

- `research_evidence/` sanitized export for independent verification (transcripts, configs, scenarios, evaluations, statistics, audit, timeline, selected cases, independent review package)
- `scripts/export_research_evidence.py` reproducible exporter
- README section: Research Evidence and Independent Verification

### Notes

- Verified core counts from stored files: 38 conversations / 266 responses
- Exact HTTP request logs were not originally stored; per-stage request histories are explicitly marked reconstructed
- No new paid experiments in this update

## 2026-03-11 — Validation / analysis layer

### Added

- Blinded manual evaluation UI + separate researcher-evaluation API channel
- Transcript explorer with suggested qualitative tags and side-by-side comparison
- Methodological audit (counts, replacements, history, scoring flags)
- Stage-level descriptive analysis (distributions, ceiling notes, familiar vs novel)
- Optional unguided follow-up scenario (`followup_unguided_copper`) in separate `ince_followup` dataset; paid runs require explicit approval
- Philosophical research notebook with structured blank fields
- Professor-facing evidence export packet
- Scenario: `nareth_novel.json`

### Notes

- No additional large-scale paid experiments in this phase
- Qwen→DeepSeek replacements documented in audit; do not attribute replacements to Qwen

## 2026-03-11 — INCE Brandom experiment branch

### Added

- Inferential and Normative Competence Experiment (INCE) backend: scenarios, multi-turn runner, providers (mock, OpenAI-compatible, Anthropic), rubric, export, journal API
- Configurable scenarios: `copper_familiar`, `velin_novel`
- Academic dashboard workspace at `/ince` (overview, runner, results, network, commitments, interpretation, journal, architecture)
- Philosophy/methodology documentation suite
- Tests for scenario loading, history preservation, scoring, commitments, export, resumption, spend confirmation

### Preserved

- Week 1 Word2Vec/BERT embedding experiment workspace and prior portfolio shell

### Notes

- Pilot runs store separately from main experimental dataset
- API spend requires explicit confirmation for non-mock providers
