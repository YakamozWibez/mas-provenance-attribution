# Pre-registration 05a: feasibility pilot on HotpotQA comparison questions

Written on 3 December 2026. Committed **before** the pilot is run. No model has run on the questions listed here.

This is a **feasibility pilot**. It decides whether the design of pre-registration 05 can be run as planned. It does **not** test any hypothesis about declared sources, and no measure of the judge's accuracy is computed (see "What the pilot does not look at").

## Why pre-registration 05

Pre-registrations 02–04 found that declared sources help an LLM judge attribute errors when traces lose the meaning of values. In those studies meaning was removed by us (words stripped), and errors were injected by us, always as "slips": the value changed while the declared source stayed correct (`docs/results_prereg04.md`, section 5). Pre-registration 05 asks whether the result holds when:
1. meaning is lost **by the agents themselves**, because they are asked to write short messages;
2. errors also arise **naturally**;
3. injected errors include **confusions**: the declared source points to the sentence the wrong value really comes from.

## Design of pre-registration 05 (summary; fixed in detail after this pilot)

- **Questions.** HotpotQA dev set, distractor setting (CC BY-SA 4.0), comparison questions only (1,487 in the file).
- **Answer format.** The final answer states the verdict and the two compared values: `FINAL: <answer>; <first thing>: <value>; <second thing>: <value>`. A chain is correct only if the verdict and both values are correct, so a wrong value cannot hide behind a lucky yes/no or A/B verdict.
- **Agents.** Qwen/Qwen3.5-9B on Together, temperature 0, thinking off; reader, comparer, answerer. Only agent 1 sees the documents. Private reasoning (REASONING lines) is not passed to later agents and not shown to the judge.
- **Six conditions:** three writing levels × declared sources (yes/no).
  - *normal*: each item must be understandable on its own;
  - *light*: at most 8 words per item;
  - *strong*: at most 8 words per item, only the value, without repeating who or what it refers to.

  Declared sources do not count towards the limit. Compliance is measured, not enforced (no truncation).
- **Injected track.** On correct runs, the compared value of one entity in agent 1's message is replaced by the other entity's value (or, when the two values are equal, by a value of the same kind from a distractor document), written in the format of the original. The target is checked: the item must hold the entity's value and must not name only the other entity. Agents 2–3 are rerun. With sources, each injection gives two judge cases, whose declared sources for the injected element are **set by us**: **slip** cites the sentence holding the original value; **confusion** cites the sentence holding the injected value. Agents never see declared sources, so the rerun is the same for both. When the two citations are identical (both values in one sentence), the pair is marked **indistinguishable** and counted.
- **Natural track.** On wrong runs, the origin is set by a hybrid method: a strong model, given the correct answer and the reference facts, names the first wrong element and corrects it; it may also list other elements of the same message spoiled by the same mistake (for example two swapped values). The origin is:
  - **confirmed** if correcting the origin **alone** and rerunning the later agents makes the final answer correct;
  - **confirmed jointly** if the origin alone is not enough, the joint correction is, and the joint correction **without** the origin is not (the origin's correction is necessary);
  - otherwise **unconfirmed**. Labels listing an element before the origin, origins in agent 3 (no later agent to rerun) and unusable labels are counted apart.

  Unconfirmed and uncounted cases are excluded from the judge test and reported. Confirmed and jointly confirmed cases are reported separately.
- **Defects of pre-registration 04 fixed:** injected values keep the original format; no word stripping (so no spurious symbols or digits from agent names); a chain without a final answer (including an empty `FINAL:` line) is a separate outcome, never a decisive error.

## Data and procedure of the pilot

0. **Data file.** `validation-00000-of-00001.parquet` from huggingface.co/datasets/hotpotqa/hotpot_qa (config distractor; SHA-256 `c20b638c…f7c6`), converted with `code/convert_hotpot.py` (the original link in the HotpotQA README was not reachable). 7,405 questions, as in the official dev set.
1. **Questions.** 60 comparison questions drawn with seed 20261203 (`code/ids_05a.txt`, SHA-256 `2e604f35…`). Excluded before drawing: the 44 questions looked at during development (`code/used_ids_05_dev.txt`). The 60 pilot questions will be excluded from pre-registration 05.
2. **Gold values** (`gold05.py`, `openai/gpt-oss-120b`). The two entities and their supporting sentences come from the dataset; the model writes the compared value of each and, for each, an alternative value of the same kind from the distractor documents. Code checks that there are exactly two non-empty values, for two distinct entities, and that each appears in its entity's sentences. Questions failing the checks are skipped and counted.
3. **Agent run** (`run05.py`, `code/config_05a.json`). One natural run per question and condition (no repetitions); the injected track on correct runs. Values that the scoring rule cannot settle are decided by `openai/gpt-oss-120b` with the reference values in front of it; every decision records its method.
4. **Origin labelling** (`label05.py`, labeller `openai/gpt-oss-120b`) on all natural errors.
5. **Judge readability** (`judge05.py --pilot --limit 30`): 30 random cases, only to check that the judge's answers can be read. The truth is not stored.
6. **Manual checks by the author** (`checks05.py`): 30 gold values, 30 scored answers (15 scored right, 15 scored wrong), 20 natural errors labelled **blind** (the labeller's answer is in a separate file, opened after the sheet is filled).

Prompt hashes: agents `5bf4d2e0d98d8e03`, gold `1cc94a891c9d72e0`, scorer `0c253aaf2612713b`, labeller `0f2c0c22f13cc683`, judge `1b12626eeca910ba`. Config hash `832772c330adcf41`. Tests: `python tests05.py` (no model calls).

## Go / no-go criteria

The pilot **passes** only if all criteria pass.

| # | Criterion | Threshold |
|---|---|---|
| 1 | Natural runs with a wrong answer, in every condition | between 10% and 80% |
| 2 | Natural errors whose origin is confirmed or confirmed jointly by the replay | at least 50% |
| 3 | Natural runs without a final answer, in every condition | at most 15% |
| 4 | Manipulation check: in the injected track without sources, mean look-alike count $k$ of the injected element | strong > normal |
| 5 | Author agrees with the gold values | at least 28 of 30 |
| 6 | Author agrees with the scoring of the answers | at least 28 of 30 |
| 7 | Author's blind origin agrees with the labeller (same element, or another element the labeller lists for the same mistake) | at least 15 of 20 |
| 8 | Total spending of the pilot | at most 2 USD |

Reported, not gated: confirmed and jointly confirmed origins separately; injected pairs that are indistinguishable or whose source check failed; word-limit compliance per condition; questions skipped for failing gold checks; injection yield (decisive, not decisive, no final answer, no target found); counts of natural slips and confusions; share of uncertain values settled by the scorer model; readability of the judge's answers; tokens per condition.

## What happens after the pilot

- **If all criteria pass:** pre-registration 05 is written with the hypotheses, the analysis and the sample size. Pilot numbers are used **only** to size the sample (how many questions are needed for enough errors per condition) and the budget.
- **If any criterion fails:** the failure is written down, the design is changed, and a new pilot is run on **new** questions. Nothing is changed during a run, and nothing is rerun on the same questions.

## What the pilot does not look at

- The judge's accuracy, in any condition. In the pilot the judge's output is not compared with the truth.
- Any difference between conditions with and without sources in attribution.

This keeps the hypotheses of pre-registration 05 independent of the pilot.

## External audit

Before this file was committed, the pre-registration and the code were reviewed by an external LLM reviewer (ChatGPT) with an adversarial prompt (`docs/audit_05a.md`). In two rounds it found six problems, all fixed before the commit, each with a regression test in `tests05.py` (tests named "audit"):
1. scoring accepted a date with the right day and year but the wrong month, and treated an empty `FINAL:` line as a wrong answer instead of a missing one;
2. a joint correction could "confirm" an origin that was not wrong (now: origin alone, or joint correction with the origin shown to be necessary);
3. the declared sources of slip and confusion cases were inherited from the agent instead of pointing to the intended sentences, and identical pairs were not detected;
4. a gold record with fewer than two values passed the checks;
5. the injection did not check that the modified item was about the intended entity;
6. the injected value was replaced at its first occurrence in the text instead of where it was found ("card 11950, born 1950" became "card 11932, born 1950").

## Disclosures

- The dataset was inspected during development: counts of question types; 8 random comparison questions printed (to see what compared values look like); 35 more questions used to test the code with mock models (no real model calls). All 44 are excluded.
- No real model has been run on HotpotQA in this project.
- The thresholds were proposed by Claude (the AI assistant used for this work) and relaxed by the author before writing this file, without any data.

## Budget

At most 2 USD for the whole pilot (estimate about 1 USD).

## Commands (after this file is committed)

```
python tests05.py
python gold05.py  --data data/hotpot_dev_distractor_v1.json --ids ids_05a.txt --out results_05a/gold.jsonl --llm openai --model openai/gpt-oss-120b
python run05.py   --data data/hotpot_dev_distractor_v1.json --gold results_05a/gold.jsonl --ids ids_05a.txt --llm openai --model Qwen/Qwen3.5-9B --config config_05a.json --out results_05a
python label05.py --results results_05a/cmp_Qwen-Qwen3.5-9B.jsonl --data data/hotpot_dev_distractor_v1.json --gold results_05a/gold.jsonl --out results_05a/labels.jsonl --llm openai --config config_05a.json
python judge05.py --results results_05a/cmp_Qwen-Qwen3.5-9B.jsonl --labels results_05a/labels.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05a/judge_pilot.jsonl --llm openai --pilot --limit 30
python checks05.py gold   --gold results_05a/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05a/gold_check_30.md
python checks05.py score  --results results_05a/cmp_Qwen-Qwen3.5-9B.jsonl --gold results_05a/gold.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05a/score_check_30.md
python checks05.py origin --results results_05a/cmp_Qwen-Qwen3.5-9B.jsonl --labels results_05a/labels.jsonl --data data/hotpot_dev_distractor_v1.json --out results_05a/origin_check_20.md
```
