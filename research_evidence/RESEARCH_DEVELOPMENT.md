# Research development (process record)

This document records the **actual** project sequence using repository history, timestamps, and stored experimental records.  
It does **not** invent personal reflections, beliefs, or unaided discoveries.

Legend:

- **[Researcher]** — decisions/actions attributable to the student researcher’s direction of the project  
- **[AI-assisted]** — identified or implemented with AI assistance (see `methodology/AI_ASSISTANCE.md`)

---

1. **Initial research orientation** — Week 1 embedding work (Word2Vec / BERT sense similarity) as early technical exploration of distributional meaning. **[Researcher + AI-assisted implementation]**

2. **INCE research question formulated** — Brandomian framing: inferential and normative capacities associated with conceptual understanding; criteria for attributing understanding to AI. **[Researcher]** (scaffolding text assisted)

3. **Translation into behavioral tests** — Seven-stage multi-turn protocol (material inference → generalization) with familiar (copper) and novel (Velin, later Nareth) conditions. **[Researcher + AI-assisted design scaffolding]**

4. **Original experimental design / software** — FastAPI/React lab, OpenLux-compatible providers, scenario JSON, runner, lexical heuristic, export tools. **[AI-assisted implementation under researcher direction]**

5. **Original experimental runs (V1)** — Four OpenLux experiments; verified **38** completed conversations / **266** stage records. Qwen hang → process kill → DeepSeek replacements documented (not attributed as Qwen conceptual failure). **[Researcher-approved paid runs; AI-assisted execution tooling]**

6. **Preliminary results & initial reading** — High lexical totals for several models; descriptive statistics published. **[Automated outputs; interpretation reserved for researcher]**

7. **Validation tooling introduced** — Blind scoring UI, explorer, audit, notebook blanks, professor packet. **[AI-assisted]**

8. **Public evidence package** — `research_evidence/` at commit `1dc6bd4` for independent verification without local access. **[AI-assisted export]**

9. **Discovery: lexical evaluator rewards cues over semantic correctness** — Failure cases A–D (non-entailment/negation; unsupported revision; perfect scores with concession). **[AI-assisted independent review; not claimed as unaided researcher discovery]**

10. **Discovery: empty-output / token-budget confounds** — 49 empty / 66 length-terminated stage records; DeepSeek trial with 7 empty length-terminated responses scored 7/14. **[AI-assisted review + independently reproduced counts]**

11. **Discovery: missing novel-concept stipulations on later API requests** — Runner sends preamble + scripted acknowledgment only when history is empty. **[AI-assisted code audit]**

12. **Recognition: authority ambiguity over fictional concepts** — User challenges can be read as rewriting stipulations vs challenging application. **[AI-assisted methodological critique]**

13. **Methodological revisions** — Freeze V1; response-availability accounting; evaluator failure documentation; revised researcher assessment fields; implement INCE V2 protocol/scenarios. **[AI-assisted implementation]**

14. **Minimal V2 paid follow-up executed** — After explicit researcher approval: `ince_v2_20261211T134348Z_787a2366` (12/12 conversations, 84 nonempty stages, exact payloads, no scripted ack). Exported to `research_evidence/v2/`. **[Researcher-approved paid run; AI-assisted execution/export]**

15. **Final cleanup and research freeze** — Documentation consistency pass; final AI-assisted V2 observations and limitations recorded; portfolio reading index; technical development/data collection declared frozen. **[AI-assisted documentation under researcher direction]**

16. **Remaining philosophical questions** — See evidence matrix Q1–Q6; whether observable scorekeeping-like behavior warrants attribution of understanding; whether the problem is methods of attribution rather than (or in addition to) the nature of artificial understanding. **[Open — researcher]**
