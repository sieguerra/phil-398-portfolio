**Complexity: 70/100** — scope: 3; coupling: 2; risk: 3 (downloads, device quirks, caching); uncertainty: 3 (CUDA/MPS/CPU variance); verification: 2

## Problem

Experiment 01 needs real Word2Vec (Gensim, text8-trained) and BERT base uncased (HF Transformers + PyTorch) with explicit preparation, local caching, and device detection (CUDA / MPS / CPU). No model pipeline exists.

## Goal

Implement model preparation services and UI: detect device, prepare/cache Word2Vec and BERT on explicit user action only, report status/disk expectations, never auto-download on app boot.

## Approach

**Word2Vec (Model A)**
- Train via Gensim on text8 corpus downloader
- Params: vector_size=100, window=5, min_count=5, sg=1, epochs=5, workers=1, seed=42
- Cache trained model; record corpus id/version if available, params, training duration
- Handle OOV gracefully

**BERT (Model B)**
- `bert-base-uncased` via AutoTokenizer (fast) + AutoModel, `output_hidden_states=True`
- Primary layer = hidden state index 8 (document index 0 = embeddings)
- eval + inference_mode; deterministic settings where supported
- Target-word extraction via character-offset alignment; mean-pool subwords; exclude specials; validate span
- Do not use CLS/pooled output as target representation
- Alternative layers available for exploratory analysis later

UI: prepare buttons, progress, cache location, clear status (not prepared / preparing / ready / failed).

## Acceptance criteria

- [ ] App starts without downloading models
- [ ] Explicit prepare actions train/download and cache locally
- [ ] Device string reports cuda, mps, or cpu accurately
- [ ] Status API reports readiness of Word2Vec and BERT separately
- [ ] Docs state approximate disk needs and cache paths
- [ ] Unit tests for subword alignment helpers with synthetic tokenizer fixtures (no claiming empirical results)

---
Created with LLM: Composer | high | Harness: Claude Code
