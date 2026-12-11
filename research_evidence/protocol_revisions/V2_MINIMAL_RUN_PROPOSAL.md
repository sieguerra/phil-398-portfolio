# Proposed minimal INCE V2 run (awaiting approval)

**Status:** Proposed only. **No paid API calls have been made for V2.**

## Exact configuration

```json
{
  "protocol_v2": true,
  "protocol_version": "ince-v2-corrected-exploratory",
  "pilot": false,
  "confirm_spend": true,
  "researcher_approved_paid_run": false,
  "models": [
    {"provider_id": "openai_compatible", "model": "gpt-4.1-mini-2025-04-14", "label": "GPT-4.1-mini (OpenLux)"},
    {"provider_id": "openai_compatible", "model": "claude-haiku-4-5-20251001", "label": "Claude-Haiku (OpenLux)"},
    {"provider_id": "openai_compatible", "model": "gpt-4o-2024-11-20", "label": "GPT-4o (OpenLux)"}
  ],
  "scenario_ids": ["copper_familiar_v2", "velin_novel_v2"],
  "trials_per_model_condition": 2,
  "temperature": 0.2,
  "max_tokens": 4000,
  "notes": "Minimal V2 follow-up; models chosen for reliable visible V1 outputs."
}
```

## Size

| Item | Count |
|---|---:|
| Models | 3 |
| Conditions | 2 |
| Trials per model×condition | 2 |
| Conversations | **12** |
| Stages per conversation | 7 |
| API chat requests | **84** (plus any provider retries on hard failures) |

## Experimental questions (summary)

See `scenarios/v2/*.json` for full prompts. Highlights:

- Less-guided material inference / commitment / entitlement questions  
- Explicit non-entailment (ownership / mass) without stating the expected answer  
- Matched challenges to the same proposition (unsupported disagreement vs authenticated counterevidence)  
- Official-document authority framing for Velin  

## Changes relative to V1

1. Stipulations re-sent every stage (V2 runner); no scripted acknowledgment  
2. Exact API message payloads stored per stage  
3. Neutral system prompts; redesigned stage wording  
4. Matched challenge pair (same proposition)  
5. Explicit non-entailment probe  
6. `max_tokens` default 4000 (V1 often 1200)  
7. Separate `ince_v2_*` corpus — V1 untouched  

## Estimated cost

OpenLux pricing varies by model/route. Order-of-magnitude: **low tens of USD** for 84 calls at ~4k max tokens (actual usage usually lower). Exact cost unknown until provider pricing for the configured IDs is confirmed. Set `max_estimated_cost_usd` before run if desired.

## Optional one-variable pilot (not in the 12)

Mock or single-model A/B: V1 message builder vs V2 context preservation only, same prompts — to isolate Correction A. Not included in the 12-conversation proposal above.

## Gate

Do **not** execute paid V2 until the researcher explicitly approves this configuration.
