# Provenance and attribution in LLM multi-agent systems

**Question.** At equal task and budget, what happens when the agents of an LLM multi-agent system are forced to use structured messages and to declare their sources?

1. How much does error attribution improve, and for which kind of error?
2. How does task performance change?

Author: Emme, Independent Scholar, Italy. Exploratory work in progress.

## Status

| Step | Outcome |
|---|---|
| Pilot 1 (50 GSM8K) | STOP on criteria 4 and 5 |
| Pilot 2 (50 new GSM8K) | STOP on criterion 1 (ceiling, $P_{\text{base}} = 0.92$) |
| LLM judge on pilot 2 | sources do not help a competent attributor; the benefit seen with the deterministic rule was an artefact |
| Pre-registration 02 | test of the theorem's prediction (non-injective case): `prereg/02_non_injective.md`, committed before the run |
| Pre-registration 02 result | sources help when words are stripped: +0.355 [+0.161, +0.548] |
| Pre-registration 03 | does trace ambiguity $k$ predict the value of sources? `prereg/03_ambiguity_bound.md`, committed before the run |
| Pre-registration 03 result (100 new problems) | replicated (+0.196); ambiguity $k$ identifies hard cases (confirmed); $k$ predicting the size of the effect: inconclusive |
| Pre-registration 04 | 400 new problems: replication, filtered ambiguity $k^*$, judge without the correct answer, performance cost: `prereg/04_replication_kstar_noanswer.md`, committed before the run |
| Pre-registration 04 result | replicated (+0.279); $k$ predicts the size of the effect (supported); sources help beyond $k^*$ (accessibility); correct answer irrelevant; structure + sources cost −0.128 in accuracy |
| Pre-registration 05a (pilot) | feasibility pilot on HotpotQA comparison questions: agents write short messages themselves, natural and injected errors (slips and confusions); go/no-go criteria only, no effect measured: `prereg/05a_pilot_hotpotqa.md`, audited (`docs/audit_05a.md`) and committed before the run |
| Pre-registration 05a, amendment 1 | four technical smoke tests on excluded development questions showed mostly false errors (agents 2–3 did not see the question, dataset labelling mistakes, final-line formats); nine changes, one criterion added (incomplete final lines), criteria 1–8 unchanged, committed before the pilot: `prereg/05a_amendment_1.md`, outputs in `results/smoke_05a/` |
| Pilot 05a result | **failed** on criteria 2 (origins confirmed 32% < 50%) and 9 (incomplete final lines up to 60%): on comparison questions the "value" is ill defined, so many chains scored wrong are not wrong; pilot 05b will use date and number comparisons only: `docs/results_05a_pilot.md` |
| Pre-registration 05b (pilot) | date and number comparisons only; two labelled final lines; format-only retry; rule-only scoring; natural errors were rare in the smoke test (1 of 96), so the injected track (slips and confusions) becomes the core and natural errors are descriptive: `prereg/05b_pilot_dates_numbers.md`, audited in three rounds (`docs/audit_05b.md`: all findings reproduced and fixed) and committed before the run |
| Pilot 05b result | **failed** on criterion 4 only (incomplete final lines after injection 12.1% and 13.1% in two conditions with sources, threshold 10%); the other eight criteria pass (decisive injections 77–98%, look-alikes strong 3.15 vs normal 1.61, references and scoring 30/30, judge readable 30/30, cost ≤ 0.47 USD). Cause: a confusion makes the two values equal, agents answer "Neither" with an explanation outside the final-line grammar; pilot 05c will fix the "no winner" answer: `docs/results_05b_pilot.md` |
| Pre-registration 05c (pilot) | as 05b except the final line: an explicit instruction for the "no winner" answer and for the names, a no-winner verdict followed by an explanation read as a verdict, shortened names read (4 WTC, UCSF); same nine criteria; new questions: `prereg/05c_pilot_no_winner.md`, audited (`docs/audit_05c.md`) and committed before the run |
| Pilot 05c result | **passed** all nine criteria: decisive injections 77–95% per condition, look-alikes strong 3.22 vs normal 1.75, incomplete lines at most 9.8% (real omissions, `strong+prov`), references and scoring 30/30, judge readable 30/30, cost ≤ 0.48 USD; the plain `neither` answer replaced the 05b failure (291 of 348 injected reruns). Next: pre-registration 05 (main study): `docs/results_05c_pilot.md` |
| Exploratory (not pre-registered): agent 3's uncertainty when it overrides an injected value | when agent 3 overrides, it restores the true value in 48 of 93 cases and invents one in 45; semantic entropy is higher for invented values (+0.57 bits, 95% CI [+0.20, +0.91]) but AUROC 0.68, below the threshold fixed in advance (0.70): weak, no dedicated study; follow-up: correct natural chains are even more certain (0.20 bits) than propagated errors (0.47); entropy barely separates the two (AUROC 0.60): inconclusive under the rule fixed in advance: `docs/exploratory_entropy_plan.md` |
| Pre-registration 05 (main study) | the injected track: declared sources and the judge's accuracy, measured for the first time; two co-primary hypotheses (sources help; and more under short writing), with slips vs confusions and a re-measurement of the entropy analysis as secondary; 150 questions from the HotpotQA training split; sample size from pilot 05c. `analyze_05.py`, `config_05.json` and `build_pool05.py` committed before the run: `prereg/05_main_study.md`, audited (`docs/audit_05.md`) and committed before the run |
| Pre-registration 05 result | **both co-primary hypotheses pass.** Declared sources help the judge locate the injected error (H1a +0.096 [+0.066, +0.128]), and more under short writing (H1b within-quadruple +0.168 [+0.053, +0.274], 95 quadruples); joint claim PASS. A slip is easier to locate than a confusion (H2 +0.157 [+0.125, +0.188]), and a confusion *hurts* vs no sources (−0.052 [−0.093, −0.008]): attributability is a property of honest structure, not structure as such. Exploratory entropy AUROC 0.716 (above the 0.70 bar for the first time). Manual checks and a two-origin sensitivity leave every verdict unchanged: `docs/results_05.md`, `docs/manual_checks_claude_review.md` |

Results: [`docs/pilot2_result.md`](docs/pilot2_result.md) (pilots 1–2), [`docs/results_prereg02_03.md`](docs/results_prereg02_03.md) (pre-registrations 02–03), [`docs/results_prereg04.md`](docs/results_prereg04.md) (pre-registration 04) [`docs/results_05a_pilot.md`](docs/results_05a_pilot.md) (pilot 05a) [`docs/results_05b_pilot.md`](docs/results_05b_pilot.md) (pilot 05b), [`docs/results_05c_pilot.md`](docs/results_05c_pilot.md) (pilot 05c) and [`docs/results_05.md`](docs/results_05.md) (pre-registration 05, main study).

## Layout

```
docs/      protocol (PDF, Italian) and results
prereg/    pre-registrations, one per analysis, committed before running
code/      Python pipeline: agents, error injection, rule, LLM judge
results/   raw data per run (jsonl), reports, manual-check samples, judge decisions
```

## Reproduce

```
cd code
python3 -m venv .venv && source .venv/bin/activate && pip install openai
python tests.py                                   # tests with mock models, free
export OPENAI_BASE_URL=https://api.together.xyz/v1
read -s OPENAI_API_KEY && export OPENAI_API_KEY   # never put the key in a file
python run_pilot.py --family math --data gsm8k:data/gsm8k_test.jsonl --llm openai --model Qwen/Qwen3.5-9B
python judge.py --results results/math_gsm8k_Qwen-Qwen3.5-9B.jsonl --data gsm8k:data/gsm8k_test.jsonl \
                --model openai/gpt-oss-120b --price-in 0.2 --price-out 0.8 --max-tokens 4000
```

Pilot 1 was run with an earlier version of the code (v4). Its rescored numbers come from `code/rescore.py` (v6).

## Data and licences

- Code: MIT. Documents, pre-registrations and results: CC BY 4.0 (see `LICENSE`).

- GSM8K: OpenAI, MIT licence (`code/data/GSM8K_LICENSE`).
- HotpotQA (Yang et al., 2018): CC BY-SA 4.0. The dev distractor file is not in the repository (45 MB); download `validation-00000-of-00001.parquet` from huggingface.co/datasets/hotpotqa/hotpot_qa (config distractor) and convert it with `code/convert_hotpot.py` (see `code/data/HOTPOTQA_LICENSE`).
- `results/`: outputs generated by Qwen3.5-9B and gpt-oss-120b through Together AI.
