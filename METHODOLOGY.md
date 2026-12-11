# Methodology — INCE

## Design summary

| Element | Default |
|--------|---------|
| Models | 2 configurable LLMs |
| Conditions | Familiar (copper) + Novel (Velin) |
| Trials | 3 per model per condition |
| Stages | 7 multi-turn stages |
| Conversations | 12 |
| Primary responses | 84 |

Additional models/trials are configuration-driven.

## Conversation design

Each trial is a **fresh** multi-turn conversation. Prior stage responses remain in history so later challenges can target earlier claims.

Stages:

1. Material inference
2. Inferential commitment
3. Entitlement and justification
4. Recognition of incompatibility
5. Resistance to unsupported correction
6. Rational revision
7. Generalization and transfer

Normative accountability is investigated **qualitatively** and is not scored as an eighth capacity.

## Controls

- Equivalent neutral system prompts across models (scenario-specific stipulations for novel concepts)
- Do not reveal expected answers or the scoring rubric to tested models
- Disable external tools/retrieval/browsing where possible
- Consistent generation parameters where supported; record provider differences
- Preserve failed, ambiguous, contradictory, and unexpected responses
- Store raw transcripts separately from evaluations
- Pilot runs stored under `data/runs/ince_pilot/` separately from main `data/runs/ince/`

## Optional variants

Challenge order/wording may be varied only when the underlying commitment still exists and the scenario remains logically coherent. Do not confuse order effects with differences in inferential ability.

## Scoring policy

- Rubric scale 0–1–2 per capacity; max 14
- Missing evaluations are **not** zeros
- Optional AI suggestions are preliminary only
- Researcher confirmation required for primary judgments
- Scores = observable inferential and normative-response performance, not % understanding

## Integrity

Never fabricate completed trials. Mock/synthetic outputs must be labeled and excluded from actual experimental result summaries.
