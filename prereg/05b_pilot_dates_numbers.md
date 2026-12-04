# Pre-registration 05b: feasibility pilot on date and number comparisons

Written on 4 December 2026. Committed **before** the pilot is run; the commit that holds this file is the registration (its hash is reported with the results). No model has run on the questions of this pilot. The draft of this file and its code went through three rounds of external audit before this commit; the findings and the changes they led to are listed in `docs/audit_05b.md`.

This is a **feasibility pilot**, like 05a. It decides whether pre-registration 05 can be run as planned. It tests no hypothesis about declared sources and computes no measure of the judge's accuracy.

## Why a second pilot

Pilot 05a failed (`docs/results_05a_pilot.md`): on general comparison questions the "value" of each thing was ill defined (agents wrote "older", "closer", "33 years"), which produced false errors and many incomplete answers. Following the rule of 05a, the design was changed and a new pilot is run on new questions.

A smoke test of the changed design was run on 30 development questions (`code/used_ids_05b_dev.txt`, excluded from this pilot and from pre-registration 05; outputs in `results/smoke_05b/`). 16 passed the gold checks; with 6 conditions that is 96 natural chains. The smoke test was run with an earlier version of the scoring code; its stored outcomes are those of that version. The same final lines were then rescored with later versions of the code. The numbers are kept apart:

| Natural chains (96) | correct | wrong | incomplete |
|---|---|---|---|
| stored in the smoke test (earlier scoring) | 85 | 5 | 6 |
| rescored with the code of this commit | 95 | 1 | 0 |

- **Why the numbers changed.** Six incomplete lines all come from one question, which names White Zombie as Rob Zombie's band. Four wrong lines were full dates scored against year-only references. The one remaining error gives *Pagliacci* three acts instead of two.
- **Injected track, stored outcomes (earlier scoring).** 85 correct chains had an injection, and 84 were decisive. Without sources, mean look-alikes were 3.21 in strong writing and 1.71 in normal. With sources, strong writing gave 1.0 for slips and 1.71 for confusions.
- **Injected track, rescored with this commit: 77 of the 84 stay decisive.**
  - *Sacred Planet*, `normal`: agent 3 restored the right year from its own knowledge, so the rerun is "not decisive".
  - Six reruns: agent 3 answered "Neither" and wrote an explanation as an extra part (`Neither; both were founded in 1873; …`). The line is outside the grammar below, so it is now "incomplete". The smoke test was run before the stricter grammar existed, so these lines never triggered the format-only retry. In the pilot they will trigger it.
  - The 10 chains that became correct only on rescoring had no injection, so their injected outcome is unknown.
- **Natural errors almost disappear:** 1 of 96 after rescoring.

On 16 questions repeated in six conditions, this says little about how often natural errors occur on other tasks. It is still too little material to study attribution. Because of this, the design of pre-registration 05 changes focus. **The injected track (slips and confusions, three writing levels, with and without sources) becomes the core of the test. Natural errors are reported descriptively only, with no hypothesis.** Agents still write short messages themselves; the errors are injected.

## Design (changes from 05a and amendment 1)

### 1. Questions and reference (gold)

The questions are HotpotQA dev distractor comparison questions whose compared values are single dates or numbers written in the supporting sentences (born first, older, founded or released first, more, larger). A word pre-filter on the question (`code/prefilter_05b.txt`) selects candidates. The gold model (`gold05.py --version 05b`) gives the two values, the kind of value and the winner. The code then checks them and skips the question if any check fails. Every reason is recorded.

- **Checks kept from 05a:** the answer follows from the sentences; the answer is one of the two things; the property is precise.
- **Kind of value:** `date` or `number` only.
- **A single quantity.** Each value is one quantity: a full date, a month and year, a year, or exactly one number. Ranges, lists, malformed numbers (`12,34`), numbers glued to letters (`Model X100`) and ordinals written as words (`eighth studio album`) are skipped. The last one is a declared limit.
- **Written in its sentence.** Each value is written in its own supporting sentence, with the same sign, scale, month and unit.
  - A full date must be a date of the sentence: `12 April 1950` against a sentence that says `12 March 1950` is skipped.
  - A month and year must be written **together** in the sentence: `May 1932` is skipped when the sentence has February 13, 1932 and May 10, 1990.
  - `−3 m` is skipped against `3 m`.
- **Winner.** The gold model's winner is checked in two ways.
  - Against the dataset answer, by name.
  - Against the direction of the comparison applied to the two values. The direction is read from the question after removing the names of the two things, so a title such as *Last Night* cannot set it. "First", "older", "fewer" mean the smaller value; "younger", "more", "larger" mean the larger; "longer" or mixed words leave it undecided. Units are converted before comparing (1 km > 900 m).

  Comparability is checked **first**, whatever the direction or the name says. The question is skipped in four cases, each recorded separately:
  - **contradiction:** either check gives another winner;
  - **tie:** the two values are equal at the level of detail both give (2005 / 2005), even when the dataset answer's name confirms a winner;
  - **incomparable:** units of different dimensions (2 km / 3 kg), a unit on one side only, or a value that cannot be ordered;
  - **undecidable:** neither check confirms the winner.

### 2. Final lines

Agent 3 ends with two labelled lines:
- `ANSWER:` (the direct answer);
- `VALUES:` (the date or number of each thing).

The instruction says the values are dates or numbers, not words such as older, earlier, more or closer. The two lines are merged into one line with this grammar:

```
<verdict>; <name>: <value>; <name>: <value>
```

There are exactly three parts, separated by `;`. Each pair is split at its last colon, since a name may contain one (`Star Wars: Episode IV`). A verdict that contains a colon followed by a number is read as a verdict only if it is exactly one of the two written names (`John Wick: Chapter 2`). The alternating form without colons and extra parts are **not** accepted.

### 3. Format-only retry

- **Trigger.** If the line is not in the grammar, or a value holds no number, agent 3 is asked once to rewrite only these lines, without changing what they say. The trigger uses the form only, never the reference. Both versions are recorded.
- **What the pilot measures.** The retry is given no reference, but the model sees its context again and **can change the content**. The pilot therefore measures **the answer obtained with at most two attempts**.
- **What is counted.** Retries where the verdict names another thing, and retries where the value given to a thing changed, compared thing by thing (values swapped between the two things count). These are counted separately for natural runs and injected reruns. When the first line cannot be compared (no verdict, or not in the grammar), the comparison is reported as not possible.

### 4. Scoring by rule only (no scorer model)

There are four outcomes: no final answer, incomplete, right and wrong.

- **Incomplete, two kinds.** `incomplete_form`: the line is not in the grammar, or a value holds no number. `incomplete_names`: the two written names cannot be assigned to the two things. A line that fails the form check is never right or wrong, so the form check and the scoring cannot disagree.
- **Names: one association for the values and the verdict.**
  - The two written names are assigned to the two things **one to one**. Exact names with their qualifiers come first, then exact names without qualifiers, then a partial match (`name_match` of 05a). So `Police Academy` and `Police Academy 2` are two things, and so are `Batman (1989 film)` and `Batman (1966 film)`. The verdict is resolved in the same way.
  - A written name that is neither thing (as the name in a pair, or as the verdict) is accepted for one of them only in two cases. First, the **question** names it: "Rob Zombie's band White Zombie". Second, it is exactly the **dataset answer**, and that thing is the winner: "Jorge Leal Amado de Faria" for Jorge Amado.
  - Names found only in the supporting sentences are **not** accepted, for example a director (`Sam Raimi` for his film) or a birth name (`Steven Victor Tallarico` for Steven Tyler). Such a line is `incomplete_names`, whether the name is in a pair or in the verdict.
  - A verdict that names no thing and is not a name from the documents is a **wrong** answer, not an incomplete one: "Neither", "They are the same age", "Cannot determine", a number.
- **Values.** A value is wrong if it holds a negation that the reference lacks, a malformed number, or two different dates.
  - **Full dates** must agree in day, month and year, and hold no other number. The written forms `12 March 1950`, `March 12, 1950` and `1950-03-12` are the same date.
  - **A full date against a less detailed reference** (year, or month and year) is right if they agree.
  - **A year, or a month and year, against a full reference date** is right if they agree.
  - **A month** written must be the reference month.
  - **Numbers:** sign and decimals count (−3 is not 3, 3.1 is not 1.3, 3.50 is 3.5); a comma separates thousands only in groups of three; `1.2 million` equals 1,200,000. Every number written must be a reference number, and the key number must be there.
  - **Number words** are read up to ninety-nine (`forty-two`), plus "N hundred".
  - **Units** read: length, mass, area, time (seconds to weeks), years as a duration, percent, speed, and $ € £ (`code/r2/fam05.py: UNITS`). Different dimensions, or different units, are wrong (5 miles vs 5 km; 5 seconds vs 5 minutes). Units outside the list are not read (declared).

### 5. Injection (05b)

- The **whole** quantity is replaced. When the original value is a year inside a full date in the item (`April 22, 2004`), the whole date is replaced, so that no day or month is left without support (the item becomes `2013`, not `April 22, 2013`).
- The value written into agent 1's item is checked: it must be scored as the injected value and no longer as the original one; otherwise the attempt is dropped.
- A plain number keeps its sign and decimals: 2 → 3.5 is written `3.5`, not `3`.
- The confusion source is the sentence that holds **the value actually written**, every component of it in one expression (the same rule as "written in its sentence" above). The slip source is checked the same way.

### 6. Look-alikes $k$ (05b)

Two items are look-alikes only if their normalised text **and** their numbers, with sign and decimals, are the same. `3.5` and `35` are different items, and so are `−3` and `3`.

### 7. Everything else as in 05a and amendment 1

- agents and settings;
- three writing levels × sources;
- private reasoning;
- agents 2–3 see the question but not the documents;
- injection in the original format, with explicit slip and confusion sources;
- chains without a final answer as a separate outcome;
- 1,500-token limit.

### 8. Records

- Every injected rerun is kept, decisive or not, with its final line, score, raw outputs and an identifier (question, condition, attempt number).
- Every model call of the gold, labeller and judge steps records its tokens.

## Data and procedure

1. **Questions.** 130 candidates: `random.Random(20261207).sample(sorted(pool), 130)` (`code/ids_05b.txt`, SHA-256 `c4efa7ce…f462`). The pool is the 381 comparison questions that pass the word pre-filter and are not yes/no, after excluding the development questions of 05a and 05b and the 120 candidates of 05a. The pilot uses **the first 60 that pass the gold checks, in file order**.
2. **Gold** (`gold05.py --version 05b`, `openai/gpt-oss-120b`).
3. **Agents** (`run05.py --family 05b`, `code/config_05b.json`): one natural run per question and condition; the injected track on correct runs.
4. **Origin labelling** of natural errors (`label05.py --family 05b`): descriptive only.
5. **Judge readability** (`judge05.py --pilot --limit 30`). The truth is not stored and no accuracy is computed.
6. **Manual checks by the author** (`checks05.py`).
   - **Reference:** 30 references drawn **from the 60 questions used**, checking the values **and** the winner, plus 10 skipped questions with their reasons (reported, not gated).
   - **Scoring:** 30 scored final lines (12 scored right, 12 wrong, 6 incomplete), drawn from the natural runs and **all** injected reruns. If a group has too few lines, the shortfall is filled from the others, and the sheet prints the shares obtained.
7. **Costs** (`costs05.py`): tokens of every call, from the output files. A missing output file is an error, not a zero.

Prompt hashes:

| Prompt | Hash |
|---|---|
| agents | `c918c7121f94de72` |
| gold | `4df69efc9ef8ac33` |
| labeller | `0f2c0c22f13cc683` |
| judge | `1b12626eeca910ba` |
| config | `605c5e518200d1e4` |

The prompts are unchanged by the three audit rounds; the fixes are in the code. Tests: `python tests05b.py` (117 tests), `python tests05.py` (93) and `python tests.py` (32), 0 failures. `tests05b.py` covers the scoring, the reference checks, the injection, $k$, the retry count, the C1–C5 evaluability lines and judge readability. The manual sheets and the cost script were checked by a full run with mock models, not by unit tests.

## Go / no-go criteria

All must pass. Where each criterion is computed:
- C1–C5: section CRITERIA of the run report (`*_report.txt`), with numerator and denominator;
- C6–C7: the author's two filled sheets;
- C8: the judge's output;
- C9: the provider's usage page.

| # | Criterion | Numerator / denominator | Threshold |
|---|---|---|---|
| 1 | Decisive injections, in every condition | decisive injections / questions used (60) | at least 50% |
| 2 | Injected pairs with sources that are indistinguishable **or** whose source check failed (a pair with both defects counts once) | such pairs / decisive pairs with sources | at most 10% |
| 3 | Manipulation check: mean look-alikes $k$ of the injected element, without sources, compared at full precision | — | strong > normal |
| 4 | Incomplete final lines, in every condition, natural runs and injected reruns separately (both kinds of incomplete; the report also gives each kind) | incomplete / runs; incomplete / reruns | at most 10% each |
| 5 | No final answer, in every condition, natural runs and injected reruns separately | no final / runs; no final / reruns | at most 5% each |
| 6 | Author agrees with the reference (values and winner) | agreements / 30 | at least 28 |
| 7 | Author agrees with the scoring | agreements / 30 | at least 28 |
| 8 | Judge answers readable: the answer names an element that exists in the trace shown (an item of agents 1–3); if it names an agent (JSON field, or "Agent N" anywhere in the answer), that agent must be 1–3 and must own the element | readable / 30 | at least 29 |
| 9 | Total spending: the provider's usage page for the pilot, with `costs05.py` as a cross-check | — | at most 2 USD |

**When the criteria can be evaluated.** All of the following must hold; otherwise the pilot is **not evaluable**. That is reported as such; it is neither a pass nor a fail, and it is followed by a new pilot. The run report, the sheets and the judge script print "NOT EVALUABLE" when the sample is short.
- 60 eligible questions;
- in each of the six conditions, exactly one natural run per question;
- no zero denominator;
- 30 cases on each manual sheet;
- 30 judge cases.

The spending cap in the runner covers the agents only and is checked after each chain. The total (gold, labeller, judge included) is checked against the 2 USD threshold after the pilot.

**Reported, not gated:**
- the natural error rate per condition, and its origin labelling;
- use of the retry and how often it changed the verdict or a value;
- questions skipped, with the reason for each (contradiction, tie, incomparable, undecidable, value not in its sentence, and the others), and the author's agreement on the 10 skipped questions;
- word-limit compliance;
- tokens.

Why these thresholds:
- Criterion 1 ensures enough injected cases per condition for pre-registration 05.
- Criteria 2–3 ensure that the comparisons the hypotheses rely on can be made.
- Criteria 4–5 are stricter than in 05a, because the smoke test gave 6% and 0%. With 60 questions, 7 incomplete lines in one condition fail criterion 4.
- Criteria 6–8 check the measurement.

**What passing does not guarantee.** The criteria check feasibility, not validity. For example, a reference can pass criterion 6 on the 30 sampled questions and still be wrong elsewhere. The audits showed how a criterion can pass while measuring nothing (criterion 8 before the fix); the fixes close the known cases, not every possible one. The counterexamples of the audits show mechanisms; their frequency in the pilot is unknown.

## How $k$ is read

In the `strong` condition the agents are told to leave the names out. A higher $k$ there measures how many items become look-alikes **when that loss of context is imposed**. It does not show that agents lose names spontaneously. It is also not by itself a bound on the judge's accuracy: a judge's chance of $\frac{1}{k}$ holds only if, given everything the judge sees, the $k$ candidates are equally likely.

## After the pilot

- **All pass:** pre-registration 05 is written (hypotheses on the injected track; sample size from the pilot's yield). The pilot's numbers are used only for the sample size and the budget.
- **Any fails:** this is written down, the design is changed, and a new pilot is run on new questions.
- **Not evaluable:** written down; new pilot.

## What the pilot does not look at

The judge's accuracy in any condition; any difference in attribution with and without sources.

## Disclosures

- Pilot 05a was run and failed; its data are public.
- The smoke test on 30 development questions (excluded) was read in full by Claude, the AI assistant used for this work. Two scoring problems found there were fixed before this file: year-only references, and a second name written differently.
- Three rounds of external audit (ChatGPT, 4 December 2026; `docs/audit_05b.md`). All three gave the verdict "ready after fixes". The stopping rule was fixed before round 3: if round 3 found blocking problems, they would be fixed and the file committed without a fourth round.
  - **Round 1:** scoring counterexamples, an unverified reference winner, judge readability without a location, denominators, records for the manual checks, costs, the retry.
  - **Round 2:** the reference against its sentences and units in the winner check; the injected value truncated (2 → 3 instead of 3.5) with its source still validated; $k$ treating 3.5 and 35 as equal; names (a shared word, two exact names); number words, units, negation, malformed numbers and the grammar; evaluability of the criteria; the retry count.

  - **Round 3:** a gold month and year taken from two different dates; ties and incomparable units passing when no direction word was present; an injection that left the day and month of the original date (`April 22, 2013`) with a source holding only the year; names from the supporting sentences (a director, a birth name) treated differently in the values and in the verdict; two parser cases (`John Wick: Chapter 2`; `Batman (1989 film)` / `Batman (1966 film)`); `Agent 2:` written before a JSON answer.

  All findings were reproduced and fixed before this commit. While checking the round-3 fixes on the development data, Claude found that a verdict written as the dataset answer's own form ("Jorge Leal Amado de Faria") was scored wrong in all earlier versions. It is now accepted.
- Natural errors were rare in the smoke test. This is why they are not tested in pre-registration 05. The choice was made before any attribution measure.
- The thresholds were proposed by Claude and accepted by the author before any pilot data.

## Budget

At most 2 USD (estimate about 0.5 USD).

## Commands (after this file is committed)

```
python tests05b.py
mkdir -p results_05b
python gold05.py  --data data/hotpot_dev_distractor_v1.json --ids ids_05b.txt --out results_05b/gold.jsonl --llm openai --model openai/gpt-oss-120b --version 05b
python run05.py   --data data/hotpot_dev_distractor_v1.json --gold results_05b/gold.jsonl --ids ids_05b.txt --llm openai --model Qwen/Qwen3.5-9B --family 05b --config config_05b.json --out results_05b
python label05.py --results results_05b/cmp_Qwen-Qwen3.5-9B.jsonl --data data/hotpot_dev_distractor_v1.json --gold results_05b/gold.jsonl --out results_05b/labels.jsonl --llm openai --family 05b --config config_05b.json
python judge05.py --results results_05b/cmp_Qwen-Qwen3.5-9B.jsonl --labels results_05b/labels.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05b/judge_pilot.jsonl --llm openai --pilot --limit 30
python checks05.py gold  --gold results_05b/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05b/gold_check_30.md --n-questions 60
python checks05.py score --results results_05b/cmp_Qwen-Qwen3.5-9B.jsonl --gold results_05b/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05b/score_check_30.md
python costs05.py --dir results_05b --agents-in 0.17 --agents-out 0.25 --big-in <price> --big-out <price>
```
