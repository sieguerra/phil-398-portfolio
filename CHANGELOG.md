# Changelog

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
