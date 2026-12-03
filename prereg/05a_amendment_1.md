# Pre-registration 05a, amendment 1

Written on 3 December 2026, after pre-registration 05a was committed (commit `84eaf79`) and **before** the pilot. No pilot question has been run by any model. This amendment is committed before the pilot.

## Why an amendment

After committing 05a, the code that calls real models on HotpotQA had never been run (only mock models). Four **technical smoke tests** were run on questions of the development set, which are excluded from the pilot (`code/used_ids_05_dev.txt`): 2, 5, 5 and 10 questions, with the same models as the pilot. Their inputs and outputs are in `results/smoke_05a/`. Agents' cost: about 0.06 USD in total (plus a few cents for the gold and scorer calls).

The smoke tests showed that, as committed, the design would have produced mostly **false errors**: chains scored wrong while the agents had found the right facts. Each problem below was seen in the smoke-test outputs and checked by reading the agents' messages. The changes do not use any pilot data and do not touch the criteria or thresholds.

## What the smoke tests showed, and what changes

| # | Seen in | Problem | Change |
|---|---|---|---|
| 1 | test 1 | Agents 2 and 3 did not see the question (copied from pre-registration 04, where only agent 1 sees the task). They found the right facts but answered something else, e.g. "2" (a difference of titles) to "who won more?", or a description instead of "yes". With strong writing they did not even know the two names. | Agents 2–3 see the **question** (not the documents). The question is the same in all conditions; only agent 1 sees the documents. |
| 2 | tests 1–3 | The final line was vague ("<answer>"); agents wrote "yes" to "who was born first?". | The final line asks for "the direct answer to the QUESTION: for a who/which question, the name; for a yes/no question, yes or no", with an example of the form ("FINAL: yes; Paris: France; Lyon: France"). |
| 3 | tests 1, 3 | HotpotQA contains labelling mistakes: "Raymond (6 titles) or Huber (4 + 1)?" is labelled Huber; "Spontini (1774) or Mozart (1756), born first?" is labelled Spontini. Agents answering correctly would be scored wrong. | The gold model also states whether the dataset answer follows from the supporting sentences; if not, the question is skipped and counted. |
| 4 | test 2 | Agent 1 ran out of tokens (600) while reasoning and wrote no item (3 runs of 6 on one question). | Output limit 1,500 tokens; the reasoning is asked to be brief. Runs where agent 1 writes no item are counted (column `m1empty`). |
| 5 | test 2 | Some "comparison" questions ask what two things have in common ("building", "dog"); there is no clear verdict. | Only questions whose answer is yes/no or one of the two compared things are kept; the gold model says which of the two is the answer, so another form of the name ("Arthur Hiller Penn") is recognised. |
| 6 | test 3 | Vague properties ("former astronaut" vs "ESA astronaut", "author of espionage novels") cannot be scored without judgement. | The gold model states whether the compared property is precise (date, number, place, nationality, membership); vague ones are skipped and counted. |
| 7 | tests 3–4 | The final line was written in other forms: "Doris Lessing; 1919; Philip K. Dick; 1928" (no colons), "Are they both novelists? Yes"; names with a qualifier ("Michael Casey (poet)" vs "Michael T. Casey") were not matched. Correct answers were scored wrong. | The parser accepts names and values alternating; "yes"/"no" is found anywhere in the verdict (not both); bracketed qualifiers are ignored when matching names. |
| 8 | test 4 | Some final lines had no verdict or lacked a value ("Elswyth Thane; Cid Corman"). These are not wrong facts and have no origin to find. | Such a chain is **incomplete**: a separate outcome, like a missing final answer. It is neither a natural error nor a decisive injected error. Reported per condition, not gated. |
| 9 | test 4 | Injection left a grammar tell: "was a British director" became "was a Argentine director". | The article before the injected value is adjusted (a/an). |

Re-scoring the outputs of test 4 with the amended code (no new model calls): 32 correct, 7 incomplete, 2 wrong, 1 uncertain (settled by the scorer model in a real run), out of 42 runs. The 2 wrong ones are genuine natural errors (one is a natural confusion: an agent took the birth year of another Michael Casey from a distractor document).

## Consequence for the sample

With the filters of changes 3, 5 and 6, about a third of comparison questions are skipped. To keep 60 pilot questions, 60 more candidates were drawn from the remaining comparison questions (seed 20261205, excluding the development questions and the first 60) and **appended** to `code/ids_05a.txt` (now 120 lines; the first 60 lines are unchanged). The pilot uses **the first 60 questions that pass the gold checks, in file order** (`n_questions` in the config). Skipped questions are listed with their reason.

SHA-256 of `code/ids_05a.txt`: `1bed3a6936448dae7f3962d451058d692077e191155469d266e602cad496bd46`.

## New criterion 9 and two commitments (incomplete chains)

Incomplete chains (change 8) are wasted, can differ between conditions, and can hide errors (an agent that is confused may leave the answer unfinished instead of giving a wrong value). Before any pilot data, the following are added:

| # | Criterion | Threshold |
|---|---|---|
| 9 | Natural runs with an incomplete final line, in every condition | at most 20% |

The threshold was set after smoke test 4 (17% overall, before the example of the final-line form was added) and before the pilot. Criterion 3 (no final answer, at most 15%) is unchanged and counted separately.

Commitments:
1. The pilot report gives the share of incomplete chains with and without sources, for each writing level (natural runs and injected reruns).
2. Pre-registration 05 will repeat its primary analyses counting incomplete chains as wrong answers, and report both results.

If the pilot fails criterion 9, the first change to try in the next pilot is a format-only retry of the final line (agent 3 asked to rewrite the line in the required form without changing its content), validated on development questions first.

## What does not change

- Criteria 1–8 and their thresholds.
- What the pilot does not look at (judge accuracy; any difference between conditions with and without sources).
- The budget (at most 2 USD for the pilot).

## Updated hashes

Agents' prompts `36d1d0c39e61454b`; gold `4bc94437dfbe3f73`; scorer `0c253aaf2612713b` (unchanged); labeller `0f2c0c22f13cc683` (unchanged); judge `1b12626eeca910ba` (unchanged). Config `2307b1c70556c355`. Tests: `python tests05.py`, 93 tests, 0 failures; `python tests.py` (pre-registrations 01–04) unchanged, 0 failures.

## Commands

As in 05a, with `ids_05a.txt` (120 candidates) given to `gold05.py` and to `run05.py`; `run05.py` keeps the first 60 eligible.

## Note on the smoke tests

Smoke test 4 was run twice by mistake: the second run re-created `gold.jsonl` and the report but found all agent runs already done, so `cmp_Qwen-Qwen3.5-9B.jsonl` is from the first run.
