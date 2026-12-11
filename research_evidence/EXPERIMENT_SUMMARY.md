# Experiment summary

## Verified observations

- Core real completed conversations: **38**
- Core real stage responses: **266**
- Count check vs previously reported 38/266: **True**

## Preliminary automated assessments

- Automated total-score mean (core): 11.842105263157896
- Researcher-confirmed totals available: n=0

## Do not conclude

These data do not establish that LLMs understand or do not understand language.

## Key methodological issues

The runner includes scenario.preamble (stipulations) and a scripted assistant acknowledgment only on the first API call when history is empty. Subsequent stages receive system prompt + prior stage turns + current prompt, without re-sending the original stipulation block.
