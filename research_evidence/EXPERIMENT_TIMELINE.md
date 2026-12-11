# Experiment timeline

This timeline is reconstructed from Git history and stored experimental records.
It does not invent personal reflections. AI assistance in software/experimental design is disclosed in `methodology/AI_ASSISTANCE.md`.

## Git commits (repository history)

```
3581fcf	2026-11-25	Initial commit: PHIL 398 portfolio scaffold
6ce6856	2026-11-25	Add Language & Meaning Lab roadmap and issue specs
3c5aeb4	2026-11-25	feat(#1): scaffold Language & Meaning Lab monorepo
aaf1422	2026-11-25	feat(#2): add research app shell with sidebar, theme, and routes
0d1907f	2026-11-25	feat(#4): Week 1 research workspace UI and dataset table
ec610a2	2026-12-11	chore: preserve Week 1 embedding experiment WIP
4f260b4	2026-12-11	feat(ince): add Brandomian multi-turn experiment backend
dc9d66a	2026-12-11	feat(ince): add research dashboard and philosophical documentation
f8f9924	2026-12-11	feat(ince): add validation, blind evaluation, and analysis tools
```

## Experimental milestones (from stored records)

1. Earlier Word2Vec/BERT Week 1 embedding workspace preserved in repository history.
2. INCE research question and Brandom-inspired multi-turn design introduced.
3. Scenario files created: copper_familiar, velin_novel; later nareth_novel and followup_unguided_copper.
4. OpenLux real runs:
   - `ince_20261211T120910Z_1a29ee35` — GPT-4.1-mini + Claude Haiku × copper/Velin × 3
   - `ince_20261211T122602Z_1d9e3650` — Llama-3.1-8B + DeepSeek-flash × copper/Velin × 3
   - `ince_20261211T123554Z_d439405b` — GPT-4.1-mini + Haiku × Nareth × 3
   - `ince_20261211T124029Z_f105a85a` — GPT-4o + Qwen; Qwen Velin slots replaced by DeepSeek after hang
5. Synthetic/mock full-design and pilot runs exist but are labeled synthetic/pilot and excluded from core counts.
6. Validation tools added: blinded evaluation, explorer, audit, notebook, professor export.
7. Independent methodological review issues documented (preamble injection, scripted ack, lexical scoring, guided prompts, challenge comparability).
8. No paid corrected-protocol re-run executed in this evidence export.

## Remaining uncertainties

- Exact HTTP wire logs unavailable; request histories are reconstructed from runner semantics.
- Most scores remain automated lexical heuristics pending researcher confirmation.
