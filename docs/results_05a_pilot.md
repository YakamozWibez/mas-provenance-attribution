# Pilot 05a: result (feasibility, failed)

Author: Emme (independent researcher). 4 December 2026. Pre-registration: `prereg/05a_pilot_hotpotqa.md` (commit `84eaf79`) and `prereg/05a_amendment_1.md` (commit `828ce93`), both committed before the run. Data: `results/pilot05a/`.

## Summary

**The pilot fails** on two pre-registered criteria: incomplete final lines (criterion 9) and the share of natural errors whose origin is confirmed (criterion 2). Reading the outputs shows one main cause: on HotpotQA comparison questions, **what counts as the "value" of each thing is not well defined**. Agents write correct answers as relations ("closer", "older"), derived quantities ("33 years") or descriptions ("not tabloid"), while the reference value is a raw fact (a place, a date, a range). Many chains scored wrong are therefore not wrong, and their "origin" cannot be found or confirmed. Following the pre-registered rule, the design is changed and a new pilot (05b) will be run on new questions.

As pre-registered, the pilot did not measure the judge's accuracy or any effect of declared sources on attribution. The judge's output file contains no ground truth.

## What was run

- 120 candidate questions (`code/ids_05a.txt`); 68 passed the gold checks; the first 60 were used (19 yes/no, 41 asking which of the two).
- Skipped (52; a question can have more than one reason): vague property 19; answer neither yes/no nor one of the two things 19; dataset answer not following from the supporting sentences 16; a value not found in its supporting sentences 21; an empty value 7.
- Agents: 60 questions × 6 conditions, one natural run each, plus the injected track: 1,386 calls.
- Origin labelling on the 82 natural errors; judge readability on 30 random cases.

## Criteria

| # | Criterion | Threshold | Result | Outcome |
|---|---|---|---|---|
| 1 | Natural runs with a wrong answer, every condition | 10–80% | 13–27% | pass |
| 2 | Natural errors with origin confirmed or confirmed jointly | ≥ 50% | 26 of 82 (32%) | **fail** |
| 3 | No final answer, every condition | ≤ 15% | 0% | pass |
| 4 | Injected, no sources: mean look-alikes $k$, strong vs normal | strong > normal | 2.85 vs 1.67 | pass |
| 5 | Author agrees with gold values | ≥ 28/30 | not run (see below) | — |
| 6 | Author agrees with the scoring | ≥ 28/30 | not run (see below) | — |
| 7 | Author's blind origins agree with the labeller | ≥ 15/20 | not run (see below) | — |
| 8 | Spending | ≤ 2 USD | agents about 0.21 USD; estimated total under 1 USD (see Costs) | pass |
| 9 | Incomplete final lines, every condition | ≤ 20% | 15–60% (above 20% in 4 of 6 conditions) | **fail** |

Criteria 5–7 (manual checks) were not run: after criteria 2 and 9 had failed and the reading of the outputs had shown that the scoring of values is the weak point, the author's time was moved to the design of pilot 05b. This decision was taken after seeing the pilot's feasibility numbers and before any measure of attribution.

## Details

### Natural runs

| Condition | correct | wrong | incomplete | no final |
|---|---|---|---|---|
| normal | 0.267 | 0.133 | 0.600 | 0 |
| normal + sources | 0.367 | 0.233 | 0.400 | 0 |
| light | 0.517 | 0.233 | 0.250 | 0 |
| light + sources | 0.583 | 0.267 | 0.150 | 0 |
| strong | 0.367 | 0.250 | 0.383 | 0 |
| strong + sources | 0.550 | 0.250 | 0.200 | 0 |

Mean words per item: normal 9.7–11.4, light 4.9–5.3, strong 3.3–4.4. Agent 1 always wrote items (the 1,500-token limit fixed the empty messages seen in the smoke tests). The scorer model was used for values in 101 of 360 natural runs.

**Incomplete final lines.** A reading of 25 random incomplete lines shows two forms: values without the verdict ("King of Tokyo: 2011; Near and Far: 2017" for "which came out first?"), and the two names without values ("Paul Hindemith; Maurice Ravel"). These are real omissions, not parsing errors.

**Reported as committed (commitment 1):** incomplete lines were less frequent with declared sources (normal 0.60 vs 0.40; light 0.25 vs 0.15; strong 0.38 vs 0.20). This is descriptive and was not a hypothesis.

### Injected track

| Condition | base (correct runs) | decisive | incomplete | not decisive | no target |
|---|---|---|---|---|---|
| normal | 16 | 0.375 | 0.053 | 0.632 | 0.188 |
| normal + sources | 22 | 0.682 | 0 | 0.348 | 0.136 |
| light | 31 | 0.581 | 0.125 | 0.125 | 0.290 |
| light + sources | 35 | 0.629 | 0.194 | 0.097 | 0.314 |
| strong | 22 | 0.591 | 0.222 | 0.296 | 0.136 |
| strong + sources | 33 | 0.727 | 0.034 | 0.138 | 0.242 |

Mean look-alikes of the injected element: without sources, normal 1.67, light 1.44, strong 2.85; with sources, slip 1.00 in all writing levels, confusion 1.00 / 1.14 / 1.42. No indistinguishable pair and no failed source check. The mechanism the design relies on (strong writing creates look-alikes; a slip's source separates them; a confusion's source does so less) is present.

### Origin labelling (natural errors)

82 natural errors: confirmed 24, confirmed jointly 2, unconfirmed 37, origin in agent 3 (cannot be replayed) 16, unusable label 3.

Reading the unconfirmed cases and the agent-3 origins shows that many are **not errors**: the agents answered correctly, but wrote the values in another form than the reference, and the scorer marked them wrong. Examples:
- "Which battle took place closer to New York City?": "Fredericksburg: closer; Western Allied invasion of Germany: farther" against the reference places;
- "Which writer is older?": "Milan Kundera: older; Joseph Epstein: younger", without dates;
- "Which band was active the longest?": "33 years / 6 years" against "1983 to 2016 / 1985 to 1991";
- "Are both tabloid-style magazines?": "not tabloid" against "bimonthly American magazine".

For such chains the labeller finds no wrong element (or names a step of agent 3), and correcting a step does not change the final line, so the origin cannot be confirmed. Properties that passed the "precise" filter can still be judgement calls (tabloid, actor, record producer). In one case the reference values appear to be attributed to the wrong entities; this was not checked further.

Confirmed origins with sources were classified: slip 1, confusion 1, other 13.

### Judge readability

30 random cases: 30 of 30 answers readable. No accuracy computed; the output file contains no truth.

## Diagnosis

1. **Value definition.** For a general comparison, a correct value can be written as a fact ("1939"), a relation ("younger") or a derived quantity ("33 years"). The design recognised only the first. This produced false errors, and through them the failure of criterion 2.
2. **Final-line format.** One line holding the verdict and two values was often written without the verdict or without the values (criterion 9).

## Changes for pilot 05b (to be pre-registered before it runs)

1. **Only date and number comparisons** (born first / older; founded, released, published first; more, larger, longer). The gold model states whether the compared value is a date or a number; others are skipped. Values are scored by rule (dates and numbers), without a scorer model. About 480 such questions exist among the 1,487 comparison questions (about 411 not yet used); HotpotQA's training split has many more for pre-registration 05.
2. **Two labelled final lines**: `ANSWER:` (the direct answer) and `VALUES:` (the date or number of each thing), with an explicit instruction that values are dates or numbers, not relations.
3. **Format-only retry** (the fallback named in amendment 1): if the final lines are incomplete, agent 3 is asked once to rewrite them in the required form without changing their content; both versions are recorded. To be validated on development questions first.
4. New questions only; the 120 candidates of 05a are excluded.

## Costs

Agents (Qwen3.5-9B): 1,007,203 input and 140,195 output tokens, about 0.21 USD. Gold (120 calls), scorer, labeller (82 labels and replays) and judge (30 calls), mostly on gpt-oss-120b: estimated 0.3–0.6 USD; the exact total is in the Together dashboard. Smoke tests: about 0.10 USD.
