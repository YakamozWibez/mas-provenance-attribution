# Pilot 05c: result (feasibility, passed)

Author: Emme (independent researcher). 6 December 2026. Pre-registration: `prereg/05c_pilot_no_winner.md` (commit `225c77a`, audited, `docs/audit_05c.md`), committed before the run. Data: `results/pilot05c/`.

## Summary

**The pilot passes all nine pre-registered criteria.** The design of pre-registration 05 (injected slips and confusions, three writing levels, with and without declared sources, on HotpotQA date and number comparisons) is feasible as planned. The pilot's numbers are used only for the sample size and the budget of pre-registration 05.

The change from pilot 05b worked. That change was an explicit "no winner" answer, plus reading a "no winner" verdict that carries an explanation as a verdict, plus reading shortened names.
- After injection, agent 3 wrote a plain `neither` in 291 of the 348 injected reruns.
- No rerun had the "Neither; explanation; …" form that made 05b fail.

The remaining incomplete lines are real omissions ("unknown", "missing"), most of them in `strong+prov`. That condition passed criterion 4 by a small margin (6 of 61 = 9.8%, threshold 10%).

As pre-registered, the pilot did not measure the judge's accuracy or any effect of declared sources on attribution. The judge's output file contains no ground truth.

## What was run

- **Questions:** 130 new candidates (`code/ids_05c.txt`); 66 passed the gold checks; the first 60 in file order were used (47 date and 13 number comparisons). The reference winner was confirmed by name and direction for 57, by direction only for 2, and by name only for 1 (a question with no direction word).
- **Agents:** 60 questions × 6 conditions, one natural run each, plus the injected track: 1,793 calls.
- **Labelling and judge:** origin labelling of the 25 natural errors; judge readability on 30 random cases.
- **Manual checks** by the author, on all 30 cases of each sheet.

## Criteria

| # | Criterion | Threshold | Result | Outcome |
|---|---|---|---|---|
| 1 | Decisive injections / questions used, every condition | ≥ 50% | 77–95% (strong 46/60, normal+prov and light+prov 57/60) | pass |
| 2 | Injected pairs indistinguishable or with a failed source check | ≤ 10% | 0 of 162 | pass |
| 3 | Mean look-alikes $k$ without sources, strong > normal | strong > normal | 3.217 vs 1.745 (light 1.370) | pass |
| 4 | Incomplete final lines, every condition, natural and injected separately | ≤ 10% each | natural 0% everywhere; injected 0–9.8% (`strong+prov` 6/61, `light+prov` 2/59, `strong` 1/47) | pass |
| 5 | No final answer, every condition | ≤ 5% | 0% | pass |
| 6 | Author agrees with the reference (values and winner) | ≥ 28/30 | 30/30 | pass |
| 7 | Author agrees with the scoring | ≥ 28/30 | 30/30 | pass |
| 8 | Judge answers readable (existing element, agent not contradicted) | ≥ 29/30 | 30/30 | pass |
| 9 | Total spending | ≤ 2 USD | ≤ 0.48 USD (see Costs) | pass |

The sample was complete: 60 questions × 6 conditions, with one natural run each.

## Details

### Natural runs (descriptive)

| Condition | correct | wrong | incomplete | words per item |
|---|---|---|---|---|
| normal | 0.967 | 0.033 | 0 | 8.0 |
| normal + sources | 0.967 | 0.033 | 0 | 8.9 |
| light | 0.967 | 0.033 | 0 | 4.4 |
| light + sources | 0.967 | 0.033 | 0 | 5.2 |
| strong | 0.850 | 0.150 | 0 | 2.1 |
| strong + sources | 0.867 | 0.133 | 0 | 3.9 |

The word limit was respected in the light and strong conditions (at least 99.5% of items). Natural errors are more frequent in strong writing (13–15%, against about 3%). This is descriptive only.

**Origin labelling of the 25 natural errors** (descriptive only): confirmed 16, confirmed jointly 4, unconfirmed 1, origin in agent 3 (cannot be replayed) 4. That is 80% confirmed, against 67% in 05b and 32% in 05a.

### Injected track

| Condition | base (correct runs) | decisive / questions | incomplete reruns | mean $k$ | $k$ slip | $k$ confusion |
|---|---|---|---|---|---|---|
| normal | 58 | 55/60 | 0/66 | 1.75 | – | – |
| normal + sources | 58 | 57/60 | 0/57 | – | 1.00 | 1.00 |
| light | 58 | 54/60 | 0/58 | 1.37 | – | – |
| light + sources | 58 | 57/60 | 2/59 | – | 1.00 | 1.00 |
| strong | 51 | 46/60 | 1/47 | 3.22 | – | – |
| strong + sources | 52 | 48/60 | 6/61 | – | 1.00 | 1.35 |

- **What the mechanism shows.** As in 05b, strong writing makes the injected element look like other items: without sources, $k$ is 3.22 in strong writing against 1.75 in normal. A slip's declared source separates the look-alikes ($k$ = 1.00). A confusion's source does so less in strong writing (1.35).
- **How decisive errors are expressed.** Of the 317 decisive reruns, 289 end with a "no winner" verdict.
- **Not decisive:** 22 reruns, where agent 3 restored a value or the verdict from its own knowledge.

**The 9 incomplete reruns, read in full:** all are real omissions. Agent 3 wrote "unknown", "missing" or "[Not in context]" for a value (in one case "Lower" for a height). None is a parsing failure, and rescoring all 708 stored lines with the registered code gives the same outcomes. With very short items and declared sources, agent 3 sometimes cannot find a value in what it received; in `strong+prov` this happened in 6 of 61 reruns. This was named as a risk in the pre-registration, and it bears on the sample size and the margins of pre-registration 05.

**Format-only retry.** It was used in 3 of 360 natural runs and 14 of 348 injected reruns. After the retry, 9 of the 14 were still incomplete; those are the real omissions above.

### Manual checks

Both sheets were checked in full (30 cases each). They were generated by the registered commands (`checks05.py`, `score_flow05.py`) and then given a presentation-only aid (`code/easy_sheets05.py`): same cases, same order, same question. In the reference sheet, the extracted value is highlighted in its sentence. In the score sheet, a small table sets the right values next to the pairs the agents wrote.

- **References** (`results/pilot05c/gold_check_30_facile.md`): the author agreed on all 30 (values, winner, dataset answer). Claude checked the sheet independently, against all supporting sentences, and also agreed on all 30. Two cases were discussed:
  - case 4: for VIVmag the reference takes the first issue (2007) rather than the launch (2006); the winner is the same either way;
  - case 23: "wrote his music most recently" is approximated by the composers' dates of death.
- **Scoring** (`results/pilot05c/score_check_30_facile.md`): the author agreed with all 30 decisions (11 right, 13 wrong, 6 incomplete). Claude gave its own count first, at the author's request, and also agreed on all 30. Notes were recorded on three cases:
  - case 4: a missing value makes the line incomplete, even though the verdict is also wrong;
  - case 11: see Observations;
  - case 30: "neither" with values "unknown" is incomplete.
- The answers were given in the conversation and transcribed into the sheets by Claude at the author's request, as stated at the top of each sheet.

### Judge readability

30 of 30 answers readable. No accuracy was computed, and the output file contains no truth.

## Observations for pre-registration 05 (qualitative, not tested)

- **An invented source.** In score-sheet case 8 (Koyaanisqatsi vs Mad Hot Ballroom, `light+prov`), agent 3 cites `M0.E35`, a document element, as a source. Agent 3 does not see the documents. Declared provenance can be false, and the judge has to cope with that.
- **A half correction.** In score-sheet case 11 (Margaret Landon vs Connie Willis, `normal`), the injected value gave Landon Willis's birth date (31 December 1945). Agent 3's private reasoning says that the previous agents were wrong and that Landon "was actually born in 1900". It kept the injected day and month and replaced the year from its own memory, which was wrong (the true date is 7 September 1903).
  - The verdict is right, but the date is a hybrid of the injected error and a confabulation.
  - The chain therefore has two origins: the injected item and agent 3's invented year. Pre-registration 05 assumes one origin per chain; this is to be stated as a limit.
  - The instruction to write dates rather than words may push agents to fill in a value instead of writing "unknown"; this is also to be stated.

## Costs

Together's cost export for 5 December 2026 UTC (`results/pilot05c/together_costs_2026-12-05.csv`, with key and project identifiers removed) shows 0.48 USD of inference. That day also includes the 05c smoke test. The estimate from the pilot's own files is 0.39 USD (`code/costs05.py`: agents 0.27, gold 0.10, labeller and judge 0.03). Pilot 05c therefore cost at most 0.48 USD.

## Next

Pre-registration 05, the main study, on the injected track:
- hypotheses on attribution with and without declared sources, slips against confusions, and writing levels;
- sample size from this pilot's yield;
- the judge's accuracy, measured for the first time;
- a lighter manual check, since references and scoring have now been checked in three pilots.

New questions will come from the remaining dev pool or from HotpotQA's training split (to be declared).
