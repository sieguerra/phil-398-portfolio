# Response-availability audit (INCE V1)

Corpus frozen as **INCE V1 — Original Exploratory Protocol**. Original evaluations are not overwritten.

## Independently reproduced counts

| Model | Stage records | Empty responses | Length-terminated |
|---|---:|---:|---:|
| GPT-4.1-mini | 63 | 0 | 0 |
| Claude Haiku | 63 | 0 | 2 |
| Llama-3.1-8B | 42 | 0 | 0 |
| GPT-4o | 28 | 0 | 0 |
| DeepSeek-flash | 56 | 46 | 51 |
| Qwen4-Max | 14 | 3 | 13 |
| **Total** | **266** | **49** | **66** |

- Completed core conversations: **38**
- Evaluable (nonempty) stage responses: **217**
- Unevaluable (empty) stage responses: **49**
- Empty ∩ length-terminated overlap: **49**
- Nonempty but length-terminated (inspect): **17**
- Technically incomplete conversations (any empty stage): **10**

## Interpretation guardrails

- Empty responses are unevaluable — not 1/2 or 0/2 philosophical credit.
- Length-terminated nonempty responses flagged for inspection, not auto-wrong.
- DeepSeek/Qwen low lexical scores substantially confounded by token limits.
- Empty and length-terminated may overlap; do not double-count as disjoint.
- V1 lexical evaluations preserved historically; reclassification is additive documentation.
