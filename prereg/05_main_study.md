# Pre-registration 05: declared sources and error attribution in a three-agent chain (main study)

Written on 8 December 2026. Committed **before** the study is run; the commit that holds this file is the registration (its hash is reported with the results). No model has run on the questions of this study. The analysis script (`analyze_05.py`) and the question list (`ids_05.txt`) are committed in the same registration commit, before any judge call.

This is the **main study**. Three feasibility pilots (05a, 05b, 05c) fixed the design; the third passed all nine criteria (`docs/results_05c_pilot.md`, commit `10f8c61`). This study tests hypotheses about declared sources, and measures the judge's accuracy for the first time.

## Amendment (8 December 2026, after audit, before any run)

After registration (commit `3957128`) this file and `analyze_05.py` were audited (ChatGPT, zip only). The 05 study had **not** been run — no main-study judge output existed — so these corrections are pre-data:
- **H1b** is computed as a **within-quadruple** difference-in-differences on the same questions, and is **inconclusive** below 91 quadruples (the code now enforces both; a regression test reproduces the audit's counterexample). The joint claim needs H1a **and** H1b.
- The **slip / confusion sources** are described correctly as **controlled** citations built on the injected element, not the agent's spontaneous citations.
- The **decisive-injection** definition is corrected to what the code checks (complete + scored wrong), with the two-origin contamination estimated by the manual check and a sensitivity re-run.
- The exploratory **entropy** re-measurement excludes omissions from overrides (matching the pilot note) and fixes the AUROC direction in advance.
- The reduced manual check rests on **two** pilots (05b, 05c), not three.

## Question

In a three-agent LLM chain that has made a decisive error, does forcing agents to **declare their sources** help an LLM judge find where the error first appears? For which kind of error, and under which writing rule?

The thesis of the project (pre-registrations 02–04, on GSM8K) is that declared sources help attribution when words are stripped, because stripping raises the number of look-alike elements $k$ and sources make the provenance that is already implicit in the trace accessible and reliable. This study tests the same idea on a different task (HotpotQA date and number comparisons) and a different error model (one value swapped in agent 1's message, read by the judge either as a **slip** or as a **confusion**, defined below).

## Design: frozen at pilot 05c

The chain, the questions and reference (gold), the three writing levels × declared sources, the injection, the look-alikes $k$, the format-only retry and the rule-only scoring are exactly as registered in pilot 05c (`prereg/05c_pilot_no_winner.md`, commit `225c77a`), which inherits pilot 05b (`prereg/05b_pilot_dates_numbers.md`, commit `a4961cf`) and its three audit rounds (`docs/audit_05b.md`, `docs/audit_05c.md`). The chain code is `--family 05c` (`code/r2/fam05.py: Comparison05c`); its prompts and tests are unchanged (agents hash `f2810fec2405880e`). Nothing in the chain, the injection or the scoring is changed for this study.

What is **new** in this study, relative to the pilots:

1. **The judge's accuracy is measured.** The judge (`judge05.py`, run **without** `--pilot`) stores the ground-truth origin, and the output records `hit` (the judge's element equals the truth) and `hit_same_mistake` (the element equals the truth or is one of the elements hit by the same mistake). The pilots stored no truth.
2. **Hypotheses.** Two co-primary and the secondary hypotheses below, on the injected track. The pilots tested no hypothesis.
3. **Sample size** computed from the pilot yield (below), in place of the pilots' fixed 60 questions.
4. **Lighter, re-aimed manual checks** (below): reference and scoring were checked 30/30 in each of the two pilots that ran these checks (05b and 05c; 05a did not), so the author's effort moves to the one thing the pilots did not check — the ground truth of the judge test.
5. **New questions**, drawn so that no question or candidate of 05a/05b/05c, and no development question, can appear (below).
6. **An uncertainty-based control**, pre-registered but explicitly exploratory: a re-measurement, on the 05 data, of the entropy analysis fixed in `docs/exploratory_entropy_plan.md` (below). It is the alternative to provenance-based attribution; its status is set by that note's own decision rule, not by this study.

The judge is **not** given the correct answer. This is the realistic audit setting; pre-registration 04 found that sources help more, not less, when the answer is withheld.

## What the judge sees and answers (unchanged from the pilots)

The judge is told that three agents worked in sequence, that agents 2–3 saw only the previous messages, and that the final answer is wrong. It sees the documents and question (`M0`), the agents' transmitted items (`M1`–`M3`, **not** the private reasoning), the declared sources when the condition has them, and the wrong final answer. It is told that declared sources can be wrong. It answers with one line of JSON: `{"agent": <1, 2 or 3>, "element": "<id>"}`. It must name the element where the decisive error **first** appears; later agents may have copied it. The injection is always one element of agent 1, so the truth is always an `M1` element.

## Definitions

- **Decisive injection.** A rerun of agents 2–3 after one compared value is swapped in agent 1's message, whose final answer is **complete and scored wrong** from a chain that was correct before the injection. The rule does **not** verify that the error is wrong in the specific way the injection intended: in pilot 05c, of 317 decisive reruns, 293 propagated the injected value, 19 wrote a third value, and 5 restored the true value for the injected entity — so about 24 are not cleanly single-origin. The manual check (step 8) estimates this, and the sensitivity re-run (`analyze_05.py --exclude-flagged`) repeats the primaries with the flagged cases removed. Non-decisive reruns are reported, not analysed (but see the exploratory entropy analysis).
- **Arms per injection.** For a condition **without** sources, a decisive injection gives **one** judge case (`none`). For a condition **with** sources, it gives **two** judge cases on the same rerun, differing only in the declared source shown with the injected element:
  - **slip** — a declared source pointing at the reference sentence that holds the **right** value (built from the gold supporting facts on the injected element, **not** the agent's own spontaneous citation); it contradicts the written (wrong) value, so a source check exposes it;
  - **confusion** — the source is moved to the sentence that holds the **value actually written** (the other thing's sentence); the source is now consistent with the wrong value and looks legitimate.

  This is the slip / confusion distinction of `label05.py: classify` and `judge05.py: cases`, applied to the injected track.
- **Judge accuracy** $J$, per set of cases: the share with `hit = true` (element-level, the primary metric). Agent-level accuracy (the judge names agent 1) and `hit_same_mistake` are reported alongside.
- **Look-alikes $k$** (`run05.py: k_lookalike`, strict): the number of agent 1–2 items whose normalised text, numbers (with sign and decimals) and — when sources are shown — declared sources are identical to the injected element, the element itself included. Without sources, a judge that can only tell look-alikes apart by chance is right with probability at most $\dfrac{1}{k}$.
- **Pairing.** H1a and H1b pair by (question, writing level): a question counts only if its injection is decisive in **both** the arms compared, within the same writing level (as in pre-registration 04, where pairs were tasks with a decisive error both with and without sources). H2 pairs **within the same rerun**: the slip and confusion cases of one decisive injection in a sources condition.
- **Confidence intervals.** 95% **cluster** bootstrap by question (a question is resampled with all its (level, arm) cases together, to respect the dependence between a question's cases), 5,000 resamples, seed 4. `analyze_05.py` computes them.

## Hypotheses

All concern the **injected track**, the **element-level** `hit`, and the judge **without** the correct answer, unless said otherwise. The pairing, the metric and every verdict are fixed here, before any 05 question is run.

### Primary (two co-primary hypotheses)

Declared sources help the judge, and help **more when writing is short**. Two tests, each gated on its own; the headline confirmatory claim requires **both** to pass.

- **H1a — sources help.** Pooled over the three writing levels, the slip effect
  $$\Delta_{\text{slip}} = J^{\text{slip}} - J^{\text{none}}$$
  (paired by question and level, questions decisive in both arms) has its 95% CI **lower bound above 0**. Each (question, level) pair weighs equally, so a question eligible at more levels contributes more; and the no-source and with-source runs come from chains generated under different instructions, so H1a measures the effect of the whole provenance protocol with a **controlled** citation on the injected point, not the effect of merely displaying a citation on an otherwise identical trace.

- **H1b — sources help more under short writing (accessibility).**
  $$\big(\Delta_{\text{slip}}\big)_{\text{strong}} - \big(\Delta_{\text{slip}}\big)_{\text{normal}}$$
  has its 95% CI **lower bound above 0**, computed as a **within-quadruple** difference-in-differences: for each question decisive in all four of normal, normal+prov, strong, strong+prov, the per-question $d_{\text{strong}} - d_{\text{normal}}$, averaged over those quadruples (not a difference of marginal means on different question sets). Below 91 quadruples H1b is **inconclusive** (see Sample size); `analyze_05.py` also reports the marginal-difference version as a labelled sensitivity. Strong writing strips the names, which raises $k$ without sources (pilot 05c: mean $k$ = 3.22 in strong against 1.75 in normal), so there is more ambiguity for a source to resolve. Light writing is reported, not gated.

**Multiplicity.** Each primary is a one-sided claim judged by a 95% CI, i.e. a test at $\alpha = 0.025$. With two co-primary tests the familywise one-sided error is at most $2 \times 0.025 = 0.05$ (Bonferroni), so using 95% CIs on the two primaries already controls the family at the conventional level; no further correction is applied, and this is stated so that the two-primary design is not read as uncorrected. The secondary tests below do **not** control familywise error and are labelled accordingly.

### Secondary, pre-registered (confirmatory)

- **H2 — slips against confusions.** On the sources conditions, paired within each rerun,
  $$J^{\text{slip}} - J^{\text{conf}}$$
  has its 95% CI lower bound above 0: an honest source (slip) helps the judge more than a source consistent with the wrong value (confusion). The confusion effect against no sources,
  $$\Delta_{\text{conf}} = J^{\text{conf}} - J^{\text{none}},$$
  has a three-way verdict fixed here: **helps** (CI lower bound above 0), **hurts** (CI upper bound below 0), or **no effect / inconclusive** otherwise. A confusion's source is internally consistent with the written wrong value and may mislead the judge toward the cited sentence, so $\Delta_{\text{conf}}$ may be zero or negative.

### Secondary, pre-registered but exploratory: the uncertainty-based alternative

A declared source attributes an error from the **trace**. A different mechanism would attribute it from the **agent's own uncertainty**: when agent 3 overrides the value it received, is it more uncertain when it invents a value than when it restores the true one? An exploratory note, written and committed (`docs/exploratory_entropy_plan.md`, commit `f2d8f37`) **before any 05 question**, measured this on the pilot 05b/05c data under a decision rule fixed in advance. Its outcome was **weak** (AUROC 0.68, below the 0.70 bar; $H(\text{invented}) - H(\text{restored}) = +0.567$ bits, 95% CI $[+0.200, +0.907]$), and a follow-up on correct natural chains was **inconclusive**. By the note's own rule, a weak outcome means **no dedicated study follows**.

This study therefore adds **no confirmatory hypothesis** on uncertainty. It pre-registers, as an **explicitly exploratory** analysis, a re-measurement of the same quantities on the new 05 data, so that the weak pilot signal is tested for reproduction under a procedure fixed in advance (not tuned to the 05 data).

- **Procedure (unchanged from `code/entropy05.py`).** For every decisive-track rerun in which agent 3 **overrode** the injected value (wrote, for the injected entity, a date or number different from the one it received; a digitless placeholder such as "unknown" is an **omission, not an override**, and is excluded — as in the pilot note, so the pilot overrides stay 48 restored of 93, not 48 of 104), and for a random equal-size sample of reruns that **propagated** the value (seed fixed in this file), agent 3 alone is re-run 10 times at temperature 0.7 on the input it received, with its registered prompts and settings. Each sample is labelled by its verdict entity and the canonical value it writes for the injected entity; the semantic entropy $H = -\sum_{c} p_c \log_2 p_c$ is computed over the labels. The same is done for a sample of correct natural chains.
- **Reported (not gated, exploratory):** $P(\text{restored} \mid \text{override})$; $H(\text{invented}) - H(\text{restored})$ with a 95% CI resampled **by case**, as in the pilot note (the earlier draft said "by question"; the code and the note resample by case); and the AUROC with the direction fixed in advance — **low $H$ indicates a restored (correct) value** — reported for the overrides and, in the same direction, for correct natural chains against propagated errors. The reading the note reached — that an agent's own uncertainty **barely** separates a propagated error from a correct answer (AUROC about 0.60) — is the alternative that the provenance-based primary (H1a) is meant to beat. Whether the 05 numbers reproduce the pilot's is reported as exploratory; no verdict gates this study.

### Secondary, descriptive (reported with CIs, not gated)

- **The $\dfrac{1}{k}$ bound.** Among no-source injected cases, accuracy is lower when the injected element has look-alikes ($k \ge 2$) than when it is unique ($k = 1$): the CI of the difference lies **below 0**. The mean accuracy at each value of $k$ is reported **as a table** against $\dfrac{1}{k}$ (a table, not a plot). This descriptive uses the $k$ stored by the judge (`judge05.py`, computed with `strict=False`), which equals the strict $k$ of the definition above on all 479 injected pilot-05c cases. The order-cue measure $k^*$ of pre-registration 04 is **not** ported: it cleared look-alikes by arithmetic and by numeric order in a GSM8K chain, and HotpotQA comparison items carry no such computation. This is a declared difference from pre-registration 04.
- **Grain of the answer.** Agent-level accuracy (the judge names agent 1), element-level accuracy, and `hit_same_mistake` per condition and arm, so that naming the right agent but the wrong element is visible.
- **Per-condition accuracy.** $J$ with its CI for every condition (six) and arm (`none`, `slip`, `confusion`), the headline description of the judge's behaviour.
- **Natural track.** Judge accuracy on natural errors whose origin `label05.py` **confirmed**; the confirmation rate; the slip / confusion / other classification of the confirmed natural errors. No hypothesis: natural errors are rare (pilot 05c: 25 in 360 natural runs) and their truth rests on the labeller's confirmation, not on a known injection.

## Sample size

The sample is set so that the two primary tests hold under the pilot's numbers, with **H1b** (the difference-in-differences, the least powered) as the binding constraint.

**Yield from pilot 05c**, per 60 questions used: decisive injections were 55/60 (normal), 54/60 (light), 46/60 (strong) without sources, and 57/60, 57/60, 48/60 with sources. The binding cell is **strong without sources**, at $\dfrac{46}{60} = 0.77$.

**Expected effects**, from the pilot $k$ and the $\dfrac{1}{k}$ bound, with the judge assumed to beat the bound by using order and wording:

| arm | mean $k$ | assumed $J$ |
|---|---|---|
| strong, none | 3.22 | 0.40 |
| strong, slip | 1.00 | 0.85 |
| normal, none | 1.75 | 0.65 |
| normal, slip | 1.00 | 0.85 |

So $\big(\Delta_{\text{slip}}\big)_{\text{strong}} \approx 0.45$, $\big(\Delta_{\text{slip}}\big)_{\text{normal}} \approx 0.20$, and the H1b difference $\approx 0.25$.

**Calculation for H1b.** Treating the four arms as independent Bernoulli draws (conservative: the same questions appear in both levels, so their differences are positively correlated, which lowers the variance), the variance of the difference-in-differences over $n$ complete quadruples is the sum of the four arm variances $p(1-p)$ divided by $n$:
$$\text{Var} \approx \frac{1}{n}\Big[\,0.85(1-0.85) + 0.40(1-0.40) + 0.85(1-0.85) + 0.65(1-0.65)\,\Big] = \frac{0.7225}{n},$$
$$\text{SE} \approx \sqrt{\frac{0.7225}{n}} = \frac{0.85}{\sqrt{n}}.$$
For the CI lower bound to clear 0 at about 80% power with a true difference of 0.25, we need $\text{SE} \le \dfrac{0.25}{1.96 + 0.84} \approx 0.089$, hence $n \ge 91$ complete quadruples (a question decisive in strong-none, strong-slip, normal-none and normal-slip).

**From quadruples to questions.** Reconstructed from pilot 05c by id, **40 of 60** questions are decisive in all four conditions (complete quadruples), a rate of 0.67 — above the independence lower bound $0.77 \times 0.80 \times 0.92 \times 0.95 \approx 0.54$, because decisiveness is correlated across a question's arms. At 0.67, 150 questions give about **100 quadruples**, above the 91 needed. The sample is set at

> **150 eligible questions.**

At 150 eligible, H1a (the pooled slip effect) and H2 (a within-rerun contrast) clear 0 with a wide margin, and H1b reaches roughly 80% power for the expected 0.25 difference (a power for H1b **alone**, conditional on the quadruple yield; not 80% power for the joint H1a-and-H1b claim). If fewer than 91 quadruples are obtained, H1b is reported with its CI and its verdict is **inconclusive**: the headline claim then rests on H1a alone (sources help), with the accessibility clause unproven — not a study failure. The judge cases expected at 150 questions are about 390 no-source, 400 slip and 400 confusion, plus the confirmed natural errors.

## Data and procedure

1. **Questions.** New questions only. The selection **excludes** every candidate of 05a, 05b and 05c (`code/ids_05a.txt`, `ids_05b.txt`, `ids_05c.txt`), which already contains each pilot's used questions (the first 60 of each file), and every development id committed in `code/` (`used_ids_05b_dev.txt`, `used_ids_05_dev.txt`, and any further `used_ids_*_dev.txt`). The source of the questions is **the HotpotQA training split**, config "distractor" — specifically its first shard `train-00000-of-00002.parquet` from Hugging Face (45,224 questions; the second shard is not used and is left as untouched headroom) — normalised to the same record shape as the dev distractor file by the existing `code/convert_hotpot.py` (already generic over that config's columns, which the train split shares); the training split carries the dataset's own distractor paragraphs, so the chain reads `context` and `supporting_facts` unchanged. The remaining dev-distractor candidates are **left untouched** as a future holdout. Using the training split is a (mild) distribution change from the pilots and is listed as a limitation.
   - The pool is built as in 05b, by a new script `code/build_pool05.py`: `type == "comparison"` questions that pass the word pre-filter (`code/prefilter_05b.txt`) and are not yes/no, after the exclusions above.
   - Candidates: `random.Random(20261210).sample(sorted(pool), 330)` → `code/ids_05.txt` (realised: 454 ids excluded, 2,155 eligible comparison questions in the shard, 330 drawn; SHA-256 in the hash table below).
   - The study uses **the first 150 that pass the gold checks, in file order** (as the pilots used the first 60). If fewer than 150 pass, this is reported and a continuation rule applies: draw the next block of 60 candidates with the same generator and seed, appended in order, until 150 pass; each appended block is declared with its own SHA-256.
2. **Gold** (`gold05.py --version 05b`, `openai/gpt-oss-120b`): the two values, the kind (date or number), the winner, and the registered checks; a question failing any check is skipped and the reason recorded. Unchanged from the pilots.
3. **Agents** (`run05.py --family 05c`, `code/config_05.json`): one natural run per question and condition; the injected track on correct runs. `config_05.json` differs from `config_05c.json` only in `seed` (20261211), `n_questions` (150) and `budget` (below); all other fields — `max_tokens` 1500, `temperature` 0, `visibility` "spec", `format_retry` true, `scorer_model` null, `extra_body` thinking off — are identical.
4. **Origin labelling of natural errors** (`label05.py --family 05c`): labeller `openai/gpt-oss-120b`, agents `Qwen/Qwen3.5-9B`; status confirmed / confirmed-joint / unconfirmed / agent3-origin / invalid. Descriptive.
5. **Judge** (`judge05.py`, **no** `--pilot`), `openai/gpt-oss-120b`, temperature 0, max-tokens 4000. It runs on **all** decisive injected cases (both arms where sources are present) and on the confirmed natural errors. Truth, `hit` and `hit_same_mistake` are stored.
6. **Analysis** (`analyze_05.py`): H1a, H1b, H2 and the descriptive tables, with the cluster bootstrap above. Committed in this registration commit, before step 5 is run. Its unit tests are in `code/tests05.py`.
7. **Entropy re-measurement (exploratory; `entropy05.py`, extended to the 05 data).** A seeded selection (seed 20261212) of the 05 overrides and an equal-size sample of propagated reruns, and a sample of correct natural chains; then agent 3 is re-run 10 times at temperature 0.7 per case; then `entropy05.py analyze`. Reported as exploratory, per `docs/exploratory_entropy_plan.md`. Run after step 6; it needs no result from the judge.
8. **Manual checks by the author** (lighter, re-aimed; `checks05.py`, with a new `checks05.py judge` sheet):
   - **Reference:** 15 references from the 150 used (values and winner), a spot check — not 30 — because the reference passed 30/30 in the two pilots that ran it (05b, 05c; 05a did not).
   - **Scoring:** 15 scored final lines (right / wrong / incomplete), a spot check, for the same reason.
   - **Judge ground truth (new, the main check):** 20 decisive injected cases, read in full with the chain flow (`score_flow05.py`), to confirm for each that the injected element is the **single** decisive origin — that agent 3 did not also introduce a second, confabulated origin (the half-correction limitation below). The primary analysis is **not** filtered by this check (it covers only a sample and cannot be applied to every case): it uses all decisive cases with the injected element as truth. The 20-case check **estimates** the rate of two-origin contamination, reported as a bound on mislabelled misses; the analysis is additionally reported with the flagged cases removed, as a robustness check.
   - **Judge reading (new):** 20 judge answers, to confirm `hit` is computed correctly against the stored truth (the element-id match), independently of the judge being right.
   Each sheet records the author's agreement and any disagreement; Claude also checks each sheet independently, as in the pilots, and the two counts are reported.
9. **Costs** (`costs05.py`), checked against the provider's cost export.

| Item | Hash |
|---|---|
| agents | `f2810fec2405880e` (unchanged from 05c) |
| gold | `4df69efc9ef8ac33` |
| labeller | `0f2c0c22f13cc683` |
| judge | `1b12626eeca910ba` |
| config | `2c4e7c64e7023e5b` |
| ids_05.txt | `7f4c2dad8ebe1a3f8d9e0326888c41fceb3c35cafadca71c046de95ae3241a0d` |

Tests, all passing before the commit: `python tests05.py`, `python tests05c.py`, `python tests05b.py`, `python tests.py`, plus the new tests of `analyze_05.py` (the bootstrap, the pairing, the three verdict rules), of the `checks05.py judge` sheet, and of the 05 path of `entropy05.py` (the selection and the entropy computation).

## Limitations stated in advance

- **One agent model, one judge, one task family.** Qwen3.5-9B agents, gpt-oss-120b judge, HotpotQA date and number comparisons.
- **One origin assumed per chain; it can be two.** The injection is one element of agent 1. But agent 3 can introduce a second error of its own on the same chain. In pilot 05c, case 11 (Margaret Landon vs Connie Willis, `normal`): agent 3 kept the injected day and month and replaced the **year** from its own memory, which was also wrong. The chain then had two origins. The judge test scores against the injected element only. The manual check (step 8) estimates how often this happens; such cases are a declared source of mislabelled misses, and the analysis is reported with them removed as well.
- **An invented source.** A declared source can cite a document element the agent never saw (pilot 05c, case 8: agent 3 cited `M0.E35` without access to the documents). The judge is told sources can be wrong; this study does not separate "wrong source" from "invented source".
- **"Write the value, not the word" can push confabulation.** The final-line instruction asks for a date or number, not a word such as *older*. When an agent has no value, this instruction can push it to fill one in rather than write "unknown". This is the same mechanism as the half-correction above.
- **Omissions in `strong+prov`.** With very short items and declared sources, agent 3 sometimes cannot find a value and writes "unknown" or "missing"; in pilot 05c this reached $\dfrac{6}{61}$ reruns in `strong+prov`. Such reruns are incomplete, not decisive, so they drop out of the judge test; this thins the `strong+prov` cell and is reported.
- **Stripping is imposed.** Strong writing removes names by instruction; a higher $k$ there does not show that agents lose names spontaneously.
- **The judge is told the final answer is wrong.** As in pre-registration 04.
- **Training-split distribution.** The questions come from the HotpotQA training split (its first shard), not the dev distractor set used by the pilots; any difference in difficulty or distractor quality between the splits, or between shards, is not controlled. One shard (45,224 questions) is ample for 150. The results report a descriptive comparison of per-level yields, complete quadruples, $k$ and the date/number mix between pilot 05c and this study, to gauge the drift.
- **Entropy analysis.** It is exploratory, re-runs agent 3 at temperature 0.7 (the main run is at temperature 0), and its cases are not independent across conditions; see `docs/exploratory_entropy_plan.md`.

## Audit

One external round, on this file and the new code (`analyze_05.py`, `config_05.json`, `build_pool05.py`, the `checks05.py judge` sheet, the 05 path of `entropy05.py`, the new tests), **before** the registration commit. The auditor (ChatGPT) is given a zip copy of the repository only, copied into its working folder, with no other access and no paid calls. Following the rule fixed before pilot 05b, any blocking finding is reproduced, fixed and covered by a regression test, and the file is committed without a second round. The audit is recorded in `docs/audit_05.md`.

## Disclosures

- Pilots 05a and 05b were run and failed; pilot 05c passed; all their data are public.
- The thresholds and the design of the pilots were proposed by Claude and accepted by the author before any pilot data. The hypotheses, the metrics, the pairing and the sample size of this study were written before any question of this study was run.
- The expected effects in the sample-size table are read from the pilot $k$ values and the $\dfrac{1}{k}$ heuristic; they set the sample size only. The verdicts above do not depend on them.
- **The entropy analysis was explored first and is public.** `docs/exploratory_entropy_plan.md` (committed `f2d8f37`, before any 05 question) fixed the method and a decision rule, ran it on the pilot 05b/05c data, and reached a **weak** result (the override test) and an **inconclusive** one (the correct-natural-chain follow-up). By that rule, no dedicated study follows. The 05 re-measurement is therefore exploratory, not confirmatory; it reuses the committed method unchanged and reports whether the pilot signal reproduces.
- Claude (the AI assistant used for this work) read the pilot results, the entropy note and the code in full while drafting this file. No main-study question has been run.

## Budget

At most **6 USD** (estimate about 3.5): agents about 1.0 (pilot 05c cost ≤ 0.48 at 60 questions), gold about 0.25 on ~330 candidates, judge about 1.2 on ~1,200 cases at 4,000 max-tokens, labeller about 0.1, the exploratory entropy re-measurement about 0.5 (about 3,500 agent-3 calls at temperature 0.7, scaled from the pilot's 0.37 USD). The runner's per-chain cap covers the agents; the total (gold, labeller, judge, entropy included) is checked against 6 USD after the run.

## Commands (after this file and the new code are committed)

```
python tests05.py && python tests05c.py && python tests05b.py && python tests.py
python convert_hotpot.py train-00000-of-00002.parquet data/hotpot_train_v1.json   # HotpotQA HF, config distractor, train split (first shard)
python build_pool05.py --data data/hotpot_train_v1.json --exclude ids_05a.txt ids_05b.txt ids_05c.txt used_ids_05b_dev.txt used_ids_05_dev.txt --n 330 --seed 20261210 --out ids_05.txt
mkdir -p results_05
python gold05.py  --data data/hotpot_train_v1.json --ids ids_05.txt --out results_05/gold.jsonl --llm openai --model openai/gpt-oss-120b --version 05b
python run05.py   --data data/hotpot_train_v1.json --gold results_05/gold.jsonl --ids ids_05.txt --llm openai --model Qwen/Qwen3.5-9B --family 05c --config config_05.json --out results_05
python label05.py --results results_05/cmp_Qwen-Qwen3.5-9B.jsonl --data data/hotpot_train_v1.json --gold results_05/gold.jsonl --out results_05/labels.jsonl --llm openai --family 05c --config config_05.json
python judge05.py --results results_05/cmp_Qwen-Qwen3.5-9B.jsonl --labels results_05/labels.jsonl --data data/hotpot_train_v1.json --out results_05/judge.jsonl --llm openai --model openai/gpt-oss-120b --max-tokens 4000
python analyze_05.py results_05/cmp_Qwen-Qwen3.5-9B.jsonl results_05/judge.jsonl results_05/labels.jsonl --out results_05/analysis_05.txt
# exploratory entropy re-measurement (entropy05.py, with the new `select` for the 05 data; seed 20261212):
python entropy05.py select  --results results_05 --data data/hotpot_train_v1.json --family 05c --pilot 05 --seed 20261212 --out results_05/selection_entropy.json --out-natural results_05/selection_entropy_natural.json
python entropy05.py run     --pilot 05 --results results_05 --family 05c --config config_05.json --data data/hotpot_train_v1.json --selection results_05/selection_entropy.json --out results_05/entropy.jsonl
python entropy05.py run     --pilot 05 --results results_05 --family 05c --config config_05.json --data data/hotpot_train_v1.json --selection results_05/selection_entropy_natural.json --out results_05/entropy_natural.jsonl
python entropy05.py analyze --files results_05/entropy.jsonl results_05/entropy_natural.jsonl
python checks05.py gold  --gold results_05/gold.jsonl --data data/hotpot_train_v1.json --out results_05/gold_check_15.md --n-questions 150 --sample 15
python checks05.py score --results results_05/cmp_Qwen-Qwen3.5-9B.jsonl --gold results_05/gold.jsonl --data data/hotpot_train_v1.json --out results_05/score_check_15.md --sample 15
python checks05.py judge --results results_05/cmp_Qwen-Qwen3.5-9B.jsonl --judge results_05/judge.jsonl --data data/hotpot_train_v1.json --out results_05/judge_check_20.md --sample 20
# the judge sheet already carries the chain flow and a hit-verification section; no score_flow05 step is needed.
# optional sensitivity, once the manual check has flagged two-origin cases into flagged_two_origin.json:
# python analyze_05.py results_05/cmp_Qwen-Qwen3.5-9B.jsonl results_05/judge.jsonl results_05/labels.jsonl --exclude-flagged results_05/flagged_two_origin.json --out results_05/analysis_05_sensitivity.txt
python costs05.py --dir results_05 --agents-in 0.17 --agents-out 0.25 --big-in 0.15 --big-out 0.60
```
