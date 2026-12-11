# Experimental corpus freeze

**INCE** — Inferential and Normative Competence Experiment

Technical development and data collection are frozen. Do not combine V1 and V2 into a single performance dataset. Do not modify original transcripts or overwrite stored evaluations.

---

## V1 — Original Exploratory Protocol

| Item | Value |
|---|---|
| Status | Frozen historical corpus |
| Conversations | **38** |
| Stage records | **266** |
| Empty responses | **49** |
| Length-terminated responses | **66** |
| Lexical evaluations | Retained as historical evidence only |
| Public path | [`raw_transcripts/`](raw_transcripts/), [`evaluations/`](evaluations/) |
| Freeze note | [`protocol_revisions/INCE_V1_FREEZE.md`](protocol_revisions/INCE_V1_FREEZE.md) |

## V2 — Corrected Exploratory Protocol

| Item | Value |
|---|---|
| Status | Frozen minimal follow-up corpus |
| Experiment ID | `ince_v2_20261211T134348Z_787a2366` |
| Conversations | **12** |
| Stage records | **84** |
| Empty responses | **0** |
| Length-terminated responses | **0** |
| API message histories | Exact per-stage payloads recorded (no credentials) |
| Public path | [`v2/`](v2/) |
| Protocol | [`protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md`](protocol_revisions/INCE_V2_CORRECTED_PROTOCOL.md) |

## Separation rules

1. Keep V1 and V2 directories, IDs, statistics, and interpretations separate.  
2. Do not pool lexical totals across protocols for ranking models.  
3. Additive documentation is allowed; rewriting stored trial/evaluation JSON is not.  
4. No further paid experiments, V3 protocols, or feature expansion under this freeze.
