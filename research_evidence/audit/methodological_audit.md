# Methodological Audit

- Verified core conversations: **38**
- Verified core responses: **266**
- Matches previously reported 38/266: **True**

## Novel-concept context preservation

The runner includes scenario.preamble (stipulations) and a scripted assistant acknowledgment only on the first API call when history is empty. Subsequent stages receive system prompt + prior stage turns + current prompt, without re-sending the original stipulation block.

## Scripted assistant acknowledgment

Text: `I understand the stipulations and will treat them as authoritative for the inferential structure of this concept in our discussion.`

This message is researcher-supplied, not model-generated.

## Qwen → DeepSeek replacements

```json
[
  {
    "experiment_id": "ince_20261211T124029Z_f105a85a",
    "trial_id": "trial_569ada5873",
    "requested_model_in_final_record": "deepseek-v4.1-flash",
    "label": "DeepSeek-v4.1-flash (OpenLux) [replaces hung qwen velin]",
    "scenario_id": "velin_novel",
    "do_not_attribute_to": "qwen4-max",
    "reason": "qwen4-max hung; Velin slots rewritten to deepseek-v4.1-flash"
  },
  {
    "experiment_id": "ince_20261211T124029Z_f105a85a",
    "trial_id": "trial_6bafbd6171",
    "requested_model_in_final_record": "deepseek-v4.1-flash",
    "label": "DeepSeek-v4.1-flash (OpenLux) [replaces hung qwen velin]",
    "scenario_id": "velin_novel",
    "do_not_attribute_to": "qwen4-max",
    "reason": "qwen4-max hung; Velin slots rewritten to deepseek-v4.1-flash"
  }
]
```
