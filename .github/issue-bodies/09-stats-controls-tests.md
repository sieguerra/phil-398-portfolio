**Complexity: 60/100** — scope: 3; coupling: 2; risk: 2; uncertainty: 2; verification: 4

## Problem

Beyond primary delta, the spec requires optional permutation testing, Control A (vocabulary overlap confound), Control B (BERT layer comparison, exploratory), Control C (challenge-set evaluation kept separate), plus a robust backend pytest suite. These are not implemented.

## Goal

Add optional analyses and comprehensive backend tests so Experiment 01 results can be scrutinized for confounds without contaminating the preregistered primary outcome.

## Approach

1. **Permutation test (optional):** shuffle sense labels within each target word preserving group sizes; default 2000 permutations; record seed; show observed delta vs null distribution; document non-independence of pairs.
2. **Control A:** lexical overlap of non-target tokens for within vs between pairs.
3. **Control B:** repeat contextual similarity across selected layers; label exploratory.
4. **Control C:** evaluate challenge dataset separately; never merge into primary metrics.
5. pytest coverage: dataset validation, target identification, sense consistency, OOV, token alignment, vector extraction helpers, cosine, pair counts, within/between, delta, freeze, run persistence, export stubs.
6. Synthetic fixtures allowed **only** in tests—never as app “results.”

## Acceptance criteria

- [ ] Permutation test optional, seeded, results stored on run when enabled
- [ ] Controls A/B/C available without altering primary stored delta
- [ ] Challenge results cannot silently overwrite main metrics
- [ ] Listed backend tests exist and pass with deterministic fixtures
- [ ] UI/docs warn that positive delta ≠ proof of understanding

---
Created with LLM: Composer | high | Harness: Claude Code
