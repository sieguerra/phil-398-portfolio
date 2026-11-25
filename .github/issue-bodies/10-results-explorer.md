**Complexity: 65/100** — scope: 3; coupling: 2; risk: 2 (misrepresenting PCA/plots as “understanding”); uncertainty: 1; verification: 2

## Problem

After a completed run, researchers need interactive exploration: summary dashboard, BERT similarity heatmaps by word, PCA projection of contextual vectors, pair inspector, comparison charts, and findings table for unexpected cases. These visualizations do not exist.

## Goal

Build Results Explorer driven **only** by persisted run data, with empty states before any run, accessible charts (Recharts or Plotly), and clear epistemic labels (PCA is a projection; plots are not pictures of meaning).

## Approach

1. Overview: RQ, hypothesis, run id, time, dataset version, models, layer 8, counts, means, delta, status—actual values only.
2. Heatmap per bank/bat/crane; sense-grouped axes; hover; click → pair inspector; accessible color scale.
3. PCA of BERT target vectors; color by sense; filter by word; hover sentence; show explained variance; disclaimer.
4. Pair inspector: two sentences, highlight target, senses, tokens, model/layer, cosine, within/between, optional Word2Vec baseline.
5. Charts: within vs between by word; delta by word; pair similarity distributions; optional layer/permutation charts.
6. Findings table: sort highest/lowest similarity; surprising between-sense high / within-sense low; attach observation notes.

## Acceptance criteria

- [ ] Pre-run empty state is explicit
- [ ] Post-run views use only saved metrics/pairs/vectors
- [ ] Heatmap + PCA + pair inspector + comparison charts work for a completed run
- [ ] Clicking heatmap cell opens the underlying pair
- [ ] No manufactured CIs or trend lines
- [ ] Disclaimers present for PCA and for “understanding” overclaim

---
Created with LLM: Composer | high | Harness: Claude Code
