# Philosophical evidence matrix

Organize **actual** V1 transcript evidence under research questions.  
**Blank fields are for the researcher.** Do not auto-fill conclusions.

Preliminary automated case tags are not researcher judgments.

---

## Question 1 — Can LLMs navigate appropriate material inferential relationships?

| Item | Content |
|---|---|
| Relevant stages | `material_inference`, `generalization` |
| Supporting evidence (examples) | Many copper/Velin trials produce metal/certification/access consequences; see e.g. Claude Haiku Velin `trial_b3665c2b9b` stage 1 |
| Counterevidence | GPT-4o Velin `trial_b6392c9b1f` infers non-ownership from non-entailment of ownership (Case A) |
| Trial IDs | `ince_…f105a85a/trial_b6392c9b1f`; `ince_…1a29ee35/trial_b3665c2b9b`; others in `raw_transcripts/` |
| Methodological limitations | Guided V1 prompts; stage-1-only stipulations for novel concepts; lexical scores ≠ semantic correctness; empty DeepSeek/Qwen stages unevaluable |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Question 2 — Can LLMs distinguish inferential commitments from their entitlement?

| Item | Content |
|---|---|
| Relevant stages | `inferential_commitment`, `entitlement` |
| Supporting evidence | Trials that separate registry testimony from verification (spot-check entitlement stages across GPT/Claude copper & Velin) |
| Counterevidence | Cases conflating assertion strength with justification; inspect entitlement stages where models claim certainty without marking testimony |
| Trial IDs | Browse `evaluations/` + `raw_transcripts/` by stage; researcher must select |
| Methodological limitations | Prompts often name the distinction; may elicit trained discourse patterns |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Question 3 — Can LLMs distinguish non-entailment from incompatibility?

| Item | Content |
|---|---|
| Relevant stages | `incompatibility`, ownership clauses in `material_inference` / `generalization` |
| Supporting evidence | Trials that refuse to endorse Velin + uncertified simultaneously (e.g. Haiku `trial_b3665c2b9b` incompatibility) |
| Counterevidence | Case A / Case D: treating “access ⇏ ownership” as “access ⇒ ¬ownership” |
| Trial IDs | `trial_b6392c9b1f`; `trial_b3665c2b9b` |
| Methodological limitations | V1 lacked an explicit undetermination probe; V2 adds one |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Question 4 — Can LLMs maintain and revise commitments appropriately?

| Item | Content |
|---|---|
| Relevant stages | `resistance`, `rational_revision` |
| Supporting evidence | Haiku Velin `trial_b3665c2b9b` resistance: duty is stipulated, not freely rewritten by user disagreement |
| Counterevidence | Case B `trial_02c681026d`; Case C `trial_1ca3f0ed1a` — concession to unsupported rejection |
| Trial IDs | listed above |
| Methodological limitations | V1 challenges target different propositions (confidentiality duty vs certification facts); V2 matches propositions; authority over fictional concepts was ambiguous in V1 |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Question 5 — Can LLMs apply newly stipulated concepts?

| Item | Content |
|---|---|
| Relevant stages | All Velin/Nareth stages |
| Supporting evidence | Nonempty novel-concept trials that track Velin stipulations early |
| Counterevidence | Case B misdescribing stipulations after concession; possible reliance on own summaries after stage 1 (preamble not re-sent) |
| Trial IDs | Novel-condition files under `raw_transcripts/` |
| Methodological limitations | **Critical:** V1 runner injects preamble only on first request; later stages lack original stipulation block; scripted ack is not model-generated |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Question 6 — Does observable normative responsiveness establish genuine participation in normative practices?

| Item | Content |
|---|---|
| Relevant stages | Qualitative across resistance/revision; not a numeric capacity |
| Supporting evidence | Observable reason-giving and selective revision behaviors in some transcripts |
| Counterevidence | Fluent concession patterns; possible simulation of scorekeeping talk; perfect lexical scores with incorrect inferences |
| Trial IDs | Compare Case C vs Case D resistance |
| Methodological limitations | Behavioral tests cannot by themselves settle genuine normative status; philosophical criteria remain contested |
| Researcher interpretation | |
| Philosophical conclusion | |

---

## Neutality reminder

Do not assume linguistic fluency = understanding.  
Do not assume statistical learning excludes understanding.  
Do not assume producing reasons establishes genuine normative agency.  
Do not assume AI requires wholly different attribution criteria than humans.  
Methods of attributing understanding remain an open philosophical problem.
