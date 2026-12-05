# Pre-registration 05c: feasibility pilot, final line with a "no winner" answer

Written on 5 December 2026. Committed **before** the pilot is run; the commit that holds this file is the registration (its hash is reported with the results). No model has run on the questions of this pilot.

This is a **feasibility pilot**, like 05a and 05b. It decides whether pre-registration 05 can be run as planned. It tests no hypothesis about declared sources and computes no measure of the judge's accuracy.

## Why a third pilot

Pilot 05b (`docs/results_05b_pilot.md`) failed on one criterion only: criterion 4, incomplete final lines after injection. They reached 12.1% in `normal+prov` and 13.1% in `strong+prov`. The other eight criteria passed.

The cause:
- A confusion makes the two compared values equal, so the propagated answer is "no winner".
- The final-line format had no way to write that answer. Agent 3 added an explanation as an extra part (`Neither; they were born on the same day; A: …; B: …`), or shortened a name (`4 WTC`, `Penn State`, `UCSF`). The 05b grammar counted both as incomplete.

Following the pre-registered rule, the design is changed only where it failed, and a new pilot is run on new questions.

## Design: 05b unchanged except three points

Everything is as in pre-registration 05b (`prereg/05b_pilot_dates_numbers.md`, commit `a4961cf`), including its three audit rounds (`docs/audit_05b.md`). That covers the questions and the reference checks, the agents and settings, the three writing levels × sources, the injection and its checks, $k$, the format-only retry, the rule-only scoring, the records, the manual checks, and when the criteria are evaluable. The code is `--family 05c` (`code/r2/fam05.py: Comparison05c`). The 05b code paths and prompts are unchanged; their tests pass.

1. **Instruction to agent 3** (agents 1 and 2 have the same prompts as in 05b). Two sentences are added to the final-line block:
   > If the two values are equal, write exactly: ANSWER: neither (no explanation on that line).
   > In VALUES, write each of the two names exactly as it is written in the QUESTION.
2. **A "no winner" verdict with an explanation.**
   - A verdict that says no thing wins (it begins with neither, tie, same, both, none, simultaneously or equal) may be followed by explanation parts before the two pairs.
   - The explanation is dropped, and the line is scored as usual. A "no winner" verdict is a wrong answer when the reference has a winner.
   - A middle part that contains a colon may be a third pair (for example `A: unknown`), so it is never treated as an explanation: that line stays outside the grammar.
   - An explanation after a real winner stays outside the grammar.
   - A value written as "unknown" or "missing" stays incomplete.
   - A "no winner" verdict names no winner, even when it contains a name ("Same as Lyon", "Both share Morgan Llywelyn's date of birth"). It is never read as a name from the documents.
3. **Shortened names** are read as a weak match (the level of `name_match`). Words are read in order, starting at the thing's first word and covering at least two of its words. Each written word must be:
   - the same word;
   - the start, 4 or more letters, of the thing's next word: `Penn State` for Pennsylvania State University;
   - or a block of capitals that are the initials of its next words: `4 WTC` for 4 World Trade Center, `UCSF` for University of California, San Francisco. Words such as "of" and "the" are skipped.

   A written name with a bracket is never read as a shortened name: `RJ (Rachel Jones)` is not Robert Jordan. The one-to-one assignment of 05b still applies: `New York Rangers` is not `York City`.

**The score sheet for the manual check** now shows the chain: the agents' items, and the injected item before and after (`code/score_flow05.py`). In 05b this was added after the pilot, at the author's request.

## Development checks (before this file)

- **Replay of pilot 05b with the 05c scorer** (development use of the 05b data, declared). Of the 25 incomplete injected reruns, 22 become wrong answers (propagated errors). 3 stay incomplete, because the agent wrote "unknown". No other outcome changes: correct lines stay correct, and no natural run changes. The replay says only that the scorer reads the old lines as intended; it says nothing about how agents write under the new instruction.
- **Smoke test** on the 30 development questions of 05b (`code/used_ids_05b_dev.txt`; outputs in `results/smoke_05c/`). The gold was rebuilt with the current code; 16 questions were eligible.
  - Natural runs: 96 of 96 correct.
  - Decisive injections: 95. The verdict was written as a plain `neither` in 84 of the injected reruns: the instruction is followed.
  - Incomplete injected reruns: 2 of 107, both in `strong+prov`, where agent 3 wrote `cannot determine` with a value `unknown` or `missing`. These are real omissions (agent 3 did not find a value in what it received), not parsing failures.
- **What remains a risk.** In `strong+prov`, "unknown" values occurred in 3 of 61 reruns in pilot 05b and in 2 of 18 in the smoke test. Criterion 4 (at most 10%) could fail on real omissions in that condition. The threshold is kept: it measures what it should.

## Data and procedure

1. **Questions.** 130 new candidates: `random.Random(20261208).sample(sorted(pool), 130)` (`code/ids_05c.txt`, SHA-256 `74b15169…1502`).
   - The pool is built as in 05b: comparison questions that pass the word pre-filter and are not yes/no.
   - It excludes the development questions of 05a and 05b and the candidates of 05a and 05b, which leaves 251.
   - The pilot uses **the first 60 that pass the gold checks, in file order**.
2. **Gold** (`gold05.py --version 05b`, unchanged).
3. **Agents** (`run05.py --family 05c`, `code/config_05c.json`; injection seed 20261209).
4. **Origin labelling** (`label05.py --family 05c`): descriptive only.
5. **Judge readability** (`judge05.py --pilot --limit 30`).
6. **Manual checks by the author** (`checks05.py`, then `score_flow05.py` for the score sheet). As in 05b: 30 references from the 60 used (values and winner) plus 10 skipped, reported only; 30 scored lines (12 right, 12 wrong, 6 incomplete) from natural runs and all injected reruns.
7. **Costs** (`costs05.py`), checked against the provider's cost export.

| Item | Hash |
|---|---|
| agents | `f2810fec2405880e` (agent 3 differs from 05b) |
| gold | `4df69efc9ef8ac33` |
| labeller | `0f2c0c22f13cc683` |
| judge | `1b12626eeca910ba` |
| config | `6a64bbf5761df9c6` |

Tests: `python tests05c.py` (32), `python tests05b.py` (117), `python tests05.py` (93) and `python tests.py` (32), 0 failures.

## Go / no-go criteria

As in 05b, unchanged: same nine criteria, same thresholds, same numerators and denominators, same sources. C1–C5 come from the run report, C6–C7 from the author's sheets, C8 from the judge's output and C9 from the provider's cost export. The same rule applies on when the criteria are evaluable (60 questions × 6 conditions, one natural run each, no zero denominator, 30 cases per sheet, 30 judge cases).

| # | Criterion | Threshold |
|---|---|---|
| 1 | Decisive injections / questions used (60), every condition | ≥ 50% |
| 2 | Injected pairs with sources indistinguishable or with a failed source check (counted once) | ≤ 10% |
| 3 | Mean look-alikes $k$ without sources, full precision | strong > normal |
| 4 | Incomplete final lines, every condition, natural runs and injected reruns separately | ≤ 10% each |
| 5 | No final answer, every condition, natural and injected separately | ≤ 5% each |
| 6 | Author agrees with the reference (values and winner) | ≥ 28/30 |
| 7 | Author agrees with the scoring | ≥ 28/30 |
| 8 | Judge answers readable (existing element of the shown trace, agent not contradicted) | ≥ 29/30 |
| 9 | Total spending | ≤ 2 USD |

**Reported, not gated:**
- how often agent 3 writes a plain `neither`, a no-winner verdict with an explanation, and a shortened name;
- everything reported in 05b.

**After the pilot:**
- **All pass:** pre-registration 05 is written. Its hypotheses are on the injected track; the sample size and the budget come from this pilot's yield.
- **Any fails:** written down; design changed; new pilot on new questions.
- **Not evaluable:** written down; new pilot.

## What the pilot does not look at

The judge's accuracy in any condition; any difference in attribution with and without sources.

## Disclosures

- Pilots 05a and 05b were run and failed; their data are public.
- The three changes were designed after reading the 25 incomplete reruns of pilot 05b, and checked on them (replay, development use). They were also checked by a smoke test on excluded development questions, which Claude (the AI assistant used for this work) read in full.
- Audit: one external round on the changes only (ChatGPT, 5 December 2026; `docs/audit_05c.md`), verdict "ready after fixes". Three blocking findings were reproduced and fixed before this commit, each with a regression test: a tie that names the winner scored correct; a third pair after "Neither" dropped as an explanation; initials read through an explicit bracket. After the fixes, pilot 05b rescored with the 05b code gives back all 719 stored outcomes, and the replay and smoke-test numbers above are unchanged.
- The thresholds are those of 05b, proposed by Claude and accepted by the author before any 05b data.

## Budget

At most 2 USD (estimate about 0.5 USD; pilot 05b cost at most 0.47 USD).

## Commands (after this file is committed)

```
python tests05c.py && python tests05b.py
mkdir -p results_05c
python gold05.py  --data data/hotpot_dev_distractor_v1.json --ids ids_05c.txt --out results_05c/gold.jsonl --llm openai --model openai/gpt-oss-120b --version 05b
python run05.py   --data data/hotpot_dev_distractor_v1.json --gold results_05c/gold.jsonl --ids ids_05c.txt --llm openai --model Qwen/Qwen3.5-9B --family 05c --config config_05c.json --out results_05c
python label05.py --results results_05c/cmp_Qwen-Qwen3.5-9B.jsonl --data data/hotpot_dev_distractor_v1.json --gold results_05c/gold.jsonl --out results_05c/labels.jsonl --llm openai --family 05c --config config_05c.json
python judge05.py --results results_05c/cmp_Qwen-Qwen3.5-9B.jsonl --labels results_05c/labels.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05c/judge_pilot.jsonl --llm openai --pilot --limit 30
python checks05.py gold  --gold results_05c/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05c/gold_check_30.md --n-questions 60
python checks05.py score --results results_05c/cmp_Qwen-Qwen3.5-9B.jsonl --gold results_05c/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05c/score_check_30.md
python score_flow05.py results_05c/cmp_Qwen-Qwen3.5-9B.jsonl results_05c/score_check_30.md results_05c/score_check_30_flusso.md
python costs05.py --dir results_05c --agents-in 0.17 --agents-out 0.25 --big-in 0.15 --big-out 0.60
```
