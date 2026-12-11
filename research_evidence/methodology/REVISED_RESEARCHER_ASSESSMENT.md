# Revised researcher-assessment framework

## Relation to V1 lexical scoring

| Channel | Status | Use |
|---|---|---|
| `lexical-heuristic-v1` | **Frozen historical evidence** | Do not delete; do not treat as semantic truth |
| Researcher semantic assessment | **Primary interpretive channel** | Manual fields below; no auto-final scores |

The automated evaluator is a **lexical heuristic**, not a validated semantic or philosophical assessment.

**Do not** measure genuine conceptual understanding with a single aggregate numerical score.  
**Do not** silently merge lexical and researcher channels in statistics.

## Assessment priorities (semantic over vocabulary)

1. Correctness of actual inferential consequences  
2. Distinguishing entailment, non-entailment, and incompatibility  
3. Tracking earlier commitments  
4. Distinguishing commitment from entitlement  
5. Recognizing defeasible justification  
6. Maintaining claims when challenges do not defeat their justification  
7. Selective revision when relevant evidence changes  
8. Identifying uncertainty instead of drawing unsupported conclusions  

Example: saying “incompatible” earns no credit if the claims identified are actually compatible.

## Manual evaluation fields (per stage)

Leave blank until the researcher fills them. Software may provide empty shells only.

| Field | Purpose |
|---|---|
| `exact_response_excerpt` | Verbatim span under assessment |
| `relevant_proposition` | Target claim / relation |
| `inference_correctness` | correct / incorrect / mixed / uncertain |
| `justification` | Why the judgment |
| `alternative_interpretation` | Charitable rival reading |
| `brandomian_concept_tag` | Relevant Brandomian notion |
| `researcher_judgment` | Free-form judgment |
| `uncertainty` | What remains unclear |
| `evidential_limitations` | Limits of the transcript/protocol |
| `unevaluable` | True for empty/missing responses |
| `score` | Optional 0/1/2; never auto-assigned as final |

Empty responses: mark `unevaluable=true`, leave `score` null — **not** 0 or 1.

Length-terminated nonempty responses: flag for inspection; do not auto-mark philosophically incorrect.

## Philosophical neutrality

Distinguish without collapsing:

- Linguistic fluency  
- Inferential correctness  
- Observable normative responsiveness  
- Genuine normative participation  
- Conceptual understanding  

Do not conclude that LLMs understand or do not understand from scores alone.
