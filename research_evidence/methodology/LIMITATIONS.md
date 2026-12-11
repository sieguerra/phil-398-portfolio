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
