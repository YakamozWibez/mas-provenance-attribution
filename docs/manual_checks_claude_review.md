# Pre-registration 05 — manual checks, independent review

The pre-registration commits the author to three lighter manual checks (15 gold,
15 scoring, 20 judge cases) plus a verification of the `hit` calculation, and
states that Claude checks each sheet independently, "as in the pilots, and the
two counts are reported". This file records **Claude's independent counts**. The
author's own counts are filled on the blank sheets
(`results/results_05/gold_check_15.md`, `score_check_15.md`,
`judge_check_20.md`); the two columns are meant to be compared.

Claude reviewed each case by reading the sheet only (the support sentences, the
extracted values, the program's decision), with no access to the program's
internal state beyond what the sheet prints.

## 1. Gold sheet — reference winner (`gold_check_15.md`)

| | Claude | Author |
|---|---|---|
| Reference cases agreeing with the program | **15 / 15** | _to fill_ |
| Skipped questions with a valid skip reason | **10 / 10** | _to fill_ |

For each of the 15 cases Claude checked that the two extracted values match the
support sentences, that the winner follows from the values in the asked
direction, and that the winner equals the dataset answer. All 15 hold. The 10
skipped questions were rejected for valid reasons (value not a clean number, a
range, empty, or not present in the support).

One note, not a disagreement: case 12 (Chan Yung-jan "3" vs Kuznetsova "4" Grand
Slam finals) is internally consistent and gives the dataset answer, but the Chan
sentence is slightly ambiguous about singles vs doubles finals. Accepted as
correct.

## 2. Scoring sheet — answer correctness (`score_check_15.md`)

| | Claude | Author |
|---|---|---|
| Program decisions agreeing (GIUSTA / SBAGLIATA / INCOMPLETA) | **15 / 15** | _to fill_ |

The composition matches the sheet's expectation exactly: 6 correct, 6 wrong, 3
incomplete.
- correct (5, 6, 8, 10, 12, 13): right verdict **and** both values right;
- wrong (1, 2, 3, 4, 14, 15): a wrong value or wrong verdict, in each case
  traceable to the injected element;
- incomplete (7, 9, 11): an `unknown` value or a missing verdict →
  `incomplete_form`.

## 3. Judge sheet — truth of the judge (`judge_check_20.md`)

### 3a. Contamination: is the injected element the only decisive origin?

| | Claude | Author |
|---|---|---|
| UNICA (single origin) | **19 / 20** | _to fill_ |
| DUE (two origins) | **1 / 20** | _to fill_ |

The one two-origin case is **case 13** (Wil Francis vs Billy Idol, `strong`,
injected `M1.E2`, task `5a79c2235542996c55b2dc64`). The injection set 1982, but
agent 3 overwrote **both** values with 1955 of its own. Billy Idol 1955 is
correct; Wil Francis 1955 is a fresh error introduced by agent 3, so the
decisive error origin in the final answer is agent 3, not the injected element.
This is the exact contamination pattern the check is designed to catch (the
"Landon" case from pilot 05c). It is recorded in
`results/results_05/flagged_two_origin.json` and removed in the sensitivity
analysis (see below).

Borderline, left as UNICA: case 1 (La Belle Assemblée vs Mademoiselle), where
agent 3 supplies a second value of its own (1972) for the non-injected magazine;
the only gold-wrong value remains the injected one, so a single decisive origin.

Contamination estimate from this sample: 1/20 = 5% (descriptive, not a
threshold, as the pre-registration states).

### 3b. `hit` calculation

| | Claude | Author |
|---|---|---|
| `hit` rows computed correctly | **20 / 20** | _to fill_ |

`hit` is True exactly when the judge's chosen element equals the injected
element. The two False rows (cases 3 and 6 of the hit block) are correct because
the elements differ (`M1.E1` vs `M1.E2`; `M2.E2` vs `M1.E2`).

## Sensitivity analysis

Removing the one flagged two-origin case (case 13) and re-running
`analyze_05.py --exclude-flagged` leaves every verdict unchanged: H1a PASS
(+0.096), H1b PASS (+0.168, 95 quadruples), joint primary PASS, H2 PASS
(+0.157), confusion still hurts (−0.052). The only visible change is the
`strong none` cell (116 → 115 cases, element-level J 0.655 → 0.661) and the 1/k
bound (−0.087 → −0.084). The result does not depend on the contaminated case.
The full output is appended to `results/results_05/analysis_05.txt`.

## Summary

On Claude's independent reading the program is correct on every case checked:
15/15 gold, 15/15 scoring, 20/20 hit, and the judge's ground truth is a single
decisive origin in 19 of 20 cases. The single contaminated case (5%) does not
change any conclusion.
