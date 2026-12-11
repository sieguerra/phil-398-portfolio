# Limitations — INCE (Inferential and Normative Competence Experiment)

Technical development and data collection are **frozen**.

Final acknowledged boundaries: `research_evidence/methodology/FINAL_LIMITATIONS.md`.

---

# Limitations

## Methodological

- Small planned sample (default 12 conversations) cannot support strong causal or inferential-statistical claims.
- Provider APIs differ in system-prompt handling, tool availability, safety layers, and decoding defaults.
- Multi-turn prompt sensitivity: wording and order can affect behavior independently of “inferential ability.”
- Novel-concept condition still occurs inside natural-language prompts shaped by pretraining.
- Human scoring introduces interpretive variability; the rubric is proposed, not validated.
- Mock provider outputs are for pipeline testing only.
- **V1:** Stipulations + scripted acknowledgment only on first API request for novel concepts.
- **V1:** Lexical heuristic can assign credit to empty outputs and to semantically incorrect inferences.
- **V1:** Unsupported vs evidence challenges often target different propositions (limited comparability).
- **V1:** Authority over fictional concept definitions was ambiguous.
- **V2:** Multiple corrections change simultaneously; differences vs V1 are not singly attributable.
- Completed stage records ≠ nonempty evaluable philosophical responses (49/266 empty in V1 core).

## Philosophical

- Observable performance does not automatically establish genuine normative status or understanding.
- Scorekeeping language in model outputs may be simulated discourse rather than participation in a practice.
- Distinguishing sapience from sentience does not settle whether consciousness is required; that needs argument.
- Attributing understanding to a human–AI system vs an isolated model remains an open interpretive choice.
- Linguistic fluency, inferential correctness, observable normative responsiveness, genuine participation, and conceptual understanding are not assumed identical.
- Statistical learning neither automatically excludes nor establishes understanding.
- Producing reasons does not by itself establish genuine normative agency.
- The difficulty may lie partly in methods of attributing understanding, not only in artificial systems.
- Contrasting secondary literature (e.g., Simonelli vs Sambrotta) should be verified against the original essays.

## Technical

- Cost estimates are incomplete unless model pricing is verified for the configured identifier.
- Resumability skips completed trials but retries failed ones; partial mid-stage failures mark the trial failed.
- Local browser notes (interpretation panel) are not a substitute for the research journal API.
- Reasoning models may exhaust output budgets before visible answers; empty/length-terminated outputs must be flagged.
- V1 request histories in the public export are reconstructed; V2 logs exact payloads going forward.

---

## Final freeze summary

**INCE** — Inferential and Normative Competence Experiment

These are **acknowledged boundaries** of the completed research. They are not defects to be removed by further experiments, V3 redesign, or feature expansion under the current freeze.

1. **Multi-variable V2 change.** V2 alters several methodological factors at once (context preservation, removal of scripted acknowledgment, prompt wording, matched challenges, non-entailment probe, token budgets). Observed V1/V2 differences cannot be attributed to one correction.

2. **Lexical scores not directly comparable across V1 and V2.** Different prompts and heuristics contexts; historical V1 lexical totals must not be ranked against V2 lexical totals as competence measures.

3. **Sequential rather than branched challenges.** V2 unsupported and evidence-supported challenges occur in the same conversation sequence, not as independent matched branches from a shared frozen context.

4. **Partial guidance remains.** The V2 official concept document and system framing still structure the task; prompts are less coachy than V1 but not fully unguided.

5. **Model coverage.** DeepSeek and Qwen were excluded from the V2 minimal follow-up (chosen because V1 outputs were often empty/length-terminated for those routes).

6. **Small sample.** V2 is 12 conversations; V1 core is 38. Neither supports strong statistical generalization.

7. **Incomplete researcher-confirmed evaluation.** Semantic/philosophical researcher judgments remain largely blank; lexical channels are preliminary only.

8. **Observable competence ≠ genuine normative participation.** Behavioral inferential/normative-response patterns do not by themselves establish genuine participation in normative discursive practices or conceptual understanding.

Related: [`LIMITATIONS.md`](LIMITATIONS.md), [`../CORPUS_FREEZE.md`](../CORPUS_FREEZE.md).
