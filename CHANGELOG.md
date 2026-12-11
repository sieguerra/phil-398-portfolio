# Changelog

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
