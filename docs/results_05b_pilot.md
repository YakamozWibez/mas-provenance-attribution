# Pilot 05b: result (feasibility, failed on one criterion)

Author: Emme (independent researcher). 5 December 2026. Pre-registration: `prereg/05b_pilot_dates_numbers.md` (commit `a4961cf`, audited in three rounds, `docs/audit_05b.md`), committed before the run. Data: `results/pilot05b/`.

## Summary

**The pilot fails on criterion 4.** Incomplete final lines after injection reached 12.1% in `normal+prov` and 13.1% in `strong+prov`, above the 10% threshold. The other eight criteria pass.

The cause is a single, identifiable design gap:
- **A confusion makes the two values equal.** A confusion injection writes the other thing's value in place of the right one. The two compared values become **equal**, and agent 3 then answers "Neither".
- **That answer was often written outside the pre-registered grammar.** In 17 lines, agent 3 added an explanation as an extra part, or wrote "unknown" for a value (`Neither; they were born on the same day; A: …; B: …`). In 8 more lines it used an abbreviation the scorer could not assign ("4 WTC", "Penn State", "UCSF").
- **The format-only retry did not repair these lines.** 17 of the 25 retried reruns were still incomplete, mostly because the model rewrote the same line.
- **These lines are, in substance, injected errors that propagated.** The author's manual check of the scoring confirms this for the six such lines in its sample.

The final-line format had no slot for a "no winner" answer, which the injection itself produces.

Following the pre-registered rule, this is written down; the design will be changed and a new pilot run on new questions. As pre-registered, the pilot did not measure the judge's accuracy or any effect of declared sources on attribution. The judge's output file contains no ground truth.

## What was run

- **Questions:** 130 candidates (`code/ids_05b.txt`); 76 passed the gold checks; the first 60 in file order were used (51 date and 9 number comparisons). The reference winner of all 60 was confirmed by name and by direction (57), by direction only (2), or by name only (1, a question with no direction word).
- **Agents:** 60 questions × 6 conditions, one natural run each, plus the injected track: 1,826 calls.
- **Labelling and judge:** origin labelling of the 21 natural errors; judge readability on 30 random cases.
- **Manual checks** by the author: 30 references and 30 scored lines.

## Criteria

| # | Criterion | Threshold | Result | Outcome |
|---|---|---|---|---|
| 1 | Decisive injections / questions used, every condition | ≥ 50% | 77–98% (strong 46/60, normal 59/60) | pass |
| 2 | Injected pairs indistinguishable or with a failed source check | ≤ 10% | 0 of 163 | pass |
| 3 | Mean look-alikes $k$ without sources, strong > normal | strong > normal | 3.15 vs 1.61 (light 1.35) | pass |
| 4 | Incomplete final lines, every condition, natural and injected separately | ≤ 10% each | natural 0–1.7%; injected 0–13.1%, **above 10% in `normal+prov` (8/66) and `strong+prov` (8/61)** | **fail** |
| 5 | No final answer, every condition | ≤ 5% | 0% | pass |
| 6 | Author agrees with the reference (values and winner) | ≥ 28/30 | 30/30 | pass |
| 7 | Author agrees with the scoring | ≥ 28/30 | 30/30 | pass |
| 8 | Judge answers readable (existing element, agent not contradicted) | ≥ 29/30 | 30/30 | pass |
| 9 | Total spending | ≤ 2 USD | ≤ 0.47 USD (see Costs) | pass |

The sample was complete: 60 questions × 6 conditions, with one natural run each.

## Details

### Natural runs (descriptive)

| Condition | correct | wrong | incomplete | words per item |
|---|---|---|---|---|
| normal | 0.983 | 0.017 | 0 | 8.1 |
| normal + sources | 0.950 | 0.050 | 0 | 8.8 |
| light | 0.967 | 0.033 | 0 | 4.6 |
| light + sources | 0.933 | 0.050 | 0.017 | 5.0 |
| strong | 0.883 | 0.117 | 0 | 2.2 |
| strong + sources | 0.900 | 0.083 | 0.017 | 3.6 |

Word limit respected in the light and strong conditions: at least 99.6% of items.

**Origin labelling of the 21 natural errors** (descriptive only): confirmed 12, confirmed jointly 2, unconfirmed 3, origin in agent 3 (cannot be replayed) 4. That is 67% confirmed, against 32% in pilot 05a.

### Injected track

| Condition | base (correct runs) | decisive | incomplete reruns | mean $k$ | $k$ slip | $k$ confusion |
|---|---|---|---|---|---|---|
| normal | 59 | 59 | 0/61 | 1.61 | – | – |
| normal + sources | 57 | 56 | 8/66 | – | 1.00 | 1.02 |
| light | 58 | 54 | 3/57 | 1.35 | – | – |
| light + sources | 56 | 56 | 2/58 | – | 1.00 | 1.07 |
| strong | 53 | 46 | 4/56 | 3.15 | – | – |
| strong + sources | 54 | 51 | 8/61 | – | 1.00 | 1.51 |

- **What the mechanism shows.** Strong writing makes the injected element look like other items. Without sources, mean $k$ is 3.15, against 1.61 in normal writing. A slip's declared source separates the look-alikes ($k$ = 1.00). A confusion's source does so less in strong writing (1.51).
- **How decisive errors are expressed.** Of the 322 decisive reruns, 214 (66%) end with a "no winner" verdict ("Neither", "Tie", "Same day"), because the confusion makes the two values equal.

**Incomplete reruns (25), read in full:**
- 17 `incomplete_form`: "Neither" followed by an explanation as an extra part, or "unknown" in place of a value.
- 8 `incomplete_names`: abbreviations or short names ("4 WTC", "Penn State", "UCSF") together with a "no winner" verdict.
- 23 of the 25 have a "no winner" verdict.

**Format-only retry.**
- Used in 3 of 360 natural runs and 25 of 359 injected reruns.
- After the retry, 17 of the 25 were still incomplete; the model mostly rewrote the same line.
- Among the retries where a comparison was possible, the verdict changed in 2 of 19 and a value changed in 3 of 3.

### Manual checks

- **References** (`results/pilot05b/gold_check_30.md`): the author agreed on all 30 (values, winner and dataset answer). He also agreed with the skipping reason for 10 skipped questions; these include a dataset error ("Parsifal has more acts than Manon": 3 acts against 5).
- **Scoring** (`results/pilot05b/score_check_30_flusso.md`): the author agreed with all 30 decisions.
  - Six of them are "incomplete" by the pre-registered rule but, in substance, propagated injected errors (cases 4, 5, 15, 19, 27, 29); notes were recorded on each.
  - The first version of the sheet showed the injected text without its context. The author pointed this out, and the sheet was regenerated, with the same cases in the same order, to show the chain (agent messages, the injected item before and after). The answers were given on that version and transcribed by Claude at the author's request.
- Claude also checked both sheets independently (the reference sheet before the author's answers, the score sheet alongside them) and agreed on all 60 cases.

### Judge readability

30 of 30 answers are readable under the round-2 rule: an element that exists in the shown trace, and an agent that is not contradicted. No accuracy was computed, and the output file contains no truth.

## Diagnosis

1. **The "no winner" answer.** A confusion makes the two compared values equal, so the propagated answer is "no winner". The final-line grammar (`<verdict>; <name>: <value>; <name>: <value>`) did not tell agents how to write that answer. They added explanations, and the strict grammar adopted after audit round 2 counted those lines as incomplete. The risk was flagged in audit round 3 and in the pre-registration ("a point where criterion 4 can suffer"); it materialised in the two conditions with declared sources, where agents explain more.
2. **Abbreviations.** Agent 3 sometimes abbreviates names that the question writes in full. Under the one-to-one name rule, such a name cannot be assigned, so the line is incomplete.

## Changes for pilot 05c (to be pre-registered before it runs)

1. **Instruction.** If the two values are equal, write `ANSWER: neither`, with no explanation, and write the two names exactly as in the question.
2. **Scoring.** A "no winner" verdict followed by an explanation is read as a verdict (wrong), not as an incomplete line. Names formed from initials are recognised (WTC = World Trade Center).
3. **Development check before the pilot.** The 25 incomplete reruns of this pilot are replayed through the new scorer (declared as development use of these data). A smoke test runs on development questions.
4. **Score sheet.** It shows the flow of the chain by default (`code/score_flow05.py`).
5. **Questions.** New questions only; the 130 candidates of 05b are excluded.

## Costs

Together's cost export for 4 December 2026 (UTC; `results/pilot05b/together_costs_2026-12-04.csv`, with key and project identifiers removed) shows 0.79 USD of inference on two API keys.
- **Key A (0.32 USD):** its token counts match pilot 05a, run early on 4 December UTC.
- **Key B (0.47 USD):** its token counts match pilot 05b plus the 05b smoke test. Pilot 05b's own files record 1.22 M input tokens for the agents; key B shows 1.54 M, the difference being the smoke test.

Pilot 05b therefore cost at most 0.47 USD. The estimate from its own files is 0.39 USD (`code/costs05.py`).
