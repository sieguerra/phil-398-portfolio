# Experimental Protocol — INCE

## Before running

1. Configure providers in **Settings** and/or environment variables (see `.env.example`).
2. Prefer a **mock pilot** (`provider_id: mock`) to validate the pipeline.
3. For paid APIs, set `confirm_spend: true` and optionally `max_estimated_cost_usd`.
4. Keep pilot results separate if prompts or rubrics change afterward.

## Pilot

1. Open `/ince/runner`.
2. Select Mock providers, both scenarios, 1 trial.
3. Enable **Pilot run**.
4. Click **Run pilot / experiment (sync)**.
5. Inspect transcripts under Results; practice manual scoring.
6. Export if desired. Treat mock outputs as **synthetic example data**.

## Full experiment

1. Configure two real model slots (OpenAI-compatible and/or Anthropic).
2. Set trials_per_model_condition = 3 (default design).
3. Uncheck pilot (or keep pilot only for rehearsal).
4. Confirm spend for non-mock providers.
5. Run; resume if interrupted (`/run-sync?resume=true` or background runner).
6. Manually score all stage responses.
7. Annotate commitments and qualitative normative notes.
8. Export transcripts, CSV scores, and Markdown report.

## Manual scoring workflow

1. Open Results → select experiment/trial.
2. Read each raw response in context of prior turns.
3. Assign 0/1/2 or leave unevaluated (blank ≠ 0).
4. Write justification / alternatives / limitations.
5. Optional: request heuristic AI suggestions, then confirm or reject.
6. Save researcher evaluation only when judgments are yours.

## Importing manual transcripts

`POST /api/ince/import` with seven `stage_responses` and metadata. Mark `synthetic_example` when applicable.

## Adding invented concepts

Add a new JSON file under `scenarios/` following `velin_novel.json` (seven stages, theoretical network, stipulations). The loader validates capacity sequence.
