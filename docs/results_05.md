# Pre-registration 05 (main study) — result

**Question.** On HotpotQA date and number comparison questions, when agents
declare the source of each value, does an LLM judge locate the origin of an
injected error more accurately — and does the benefit grow when the agents'
writing is short?

**Pre-registration:** `prereg/05_main_study.md` (with amendment section),
audited in `docs/audit_05.md`, committed before the run.
**Design frozen at pilot 05c** (`run05.py --family 05c`); this study adds the
measurement of the judge's accuracy (`judge05.py` without `--pilot`), 150
questions from the HotpotQA **training** split, and an exploratory re-measurement
of the entropy analysis.

**Pre-registered commitments (verifiable).**
- Question set: `code/ids_05.txt`, SHA-256
  `7f4c2dad8ebe1a3f8d9e0326888c41fceb3c35cafadca71c046de95ae3241a0d`
  (330-candidate pool; 150 used), built with `build_pool05.py` excluding all
  pilot and development ids.
- Config hash `2c4e7c64e7023e5b`, prompts hash `f2810fec2405880e`
  (`results/results_05/cmp_Qwen-Qwen3.5-9B_info.json`); differs from
  `config_05c.json` only in seed (20261211), `n_questions` (150) and budget.
- Judge: `openai/gpt-oss-120b`. Agents: `Qwen/Qwen3.5-9B`, via Together AI.
- H1b decision gate: minimum 91 within-condition quadruples, else "inconclusive".
- Confidence intervals: cluster bootstrap by question, 5000 resamples, seed 4.
  Two co-primary tests, Bonferroni (familywise ≤ 0.05).

All numbers below are from `results/results_05/analysis_05.txt` (the main
analysis and the appended sensitivity section) and, for entropy, from
`entropy05.py analyze` on `results/results_05/entropy.jsonl` and
`entropy_natural.jsonl`. Injected judge cases analysed: 1182.

---

## Primary result — both co-primary hypotheses pass

**H1a — declared sources help the judge (pooled, slip − none).**
`+0.096` [`+0.066`, `+0.128`] → **PASS.** With a declared, correct source the
judge locates the injected element about 10 points more often than with no
sources.

**H1b — the benefit is larger when writing is short (within-quadruple
difference-in-differences, strong − normal).**
`+0.168` [`+0.053`, `+0.274`], on **95 quadruples** (≥ 91 gate) → **PASS.** The
effect of sources is larger under strong compression than under normal writing.
The marginal (not-gated) version, kept as a sensitivity, agrees: `+0.198`
[`+0.096`, `+0.300`].

**Joint primary claim ("sources help, and more under short writing"): PASS** —
both co-primary tests are positive with intervals excluding zero.

---

## Secondary results

**H2 — a slip is easier to locate than a confusion (within rerun).**
`+0.157` [`+0.125`, `+0.188`] → **PASS.** When the declared source points to the
reference sentence (slip), the judge finds the origin far more often than when
the source points to a sentence carrying the wrong value (confusion).

**Δconf — a confusion actively hurts (confusion − none).**
`−0.052` [`−0.093`, `−0.008`] → a misleading declared source leaves the judge
**worse off than no sources at all**. Declared provenance is therefore not free:
it helps when honest (slip) and harms when the declaration itself is wrong
(confusion).

**Per-condition judge accuracy** (element-level J; n = cases):

| writing | none | slip | confusion |
|---|---|---|---|
| normal | 0.963 | 0.993 | 0.985 |
| light  | 0.957 | 1.000 | 0.947 |
| strong | **0.655** | **0.898** | **0.477** |

The whole story is in the strong (short-writing) row: with no sources the judge
is already struggling (0.655); an honest source lifts it to 0.898; a misleading
source drops it to 0.477 (below no-sources). Under normal and light writing
everything is near ceiling, which is why the short-writing contrast carries H1b.

**Slip effect at light** (descriptive, not gated): `+0.047` [`+0.016`,
`+0.085`].

**1/k look-alike bound** (descriptive): no-source accuracy for k≥2 minus k=1 is
`−0.087` [`−0.155`, `−0.016`]; accuracy falls as the number of look-alike
sentences rises, as expected.

**Natural-error track** (descriptive): of 79 natural errors, 54 were confirmed
and judged, J `+0.815` [`+0.679`, `+0.953`]. Label status: 41 confirmed, 13
confirmed-joint, 9 unconfirmed, **15 agent-3 origin**, 1 invalid.

---

## Exploratory — entropy re-measurement (secondary, pre-registered as exploratory)

Agent 3 was resampled 10× at temperature 0.7; semantic entropy H (bits) was
measured per case.

- Mean H: invented values 1.579, restored-true 0.878, propagated 0.338,
  natural-correct 0.148.
- H(invented) − H(restored) = `+0.701` [`+0.364`, `+1.039`]: an invented
  override is more uncertain than a restored (true) one.
- **AUROC of low H as a sign of a restored (true) value: 0.716**, above the 0.70
  threshold fixed in advance — the first time this exploratory signal clears its
  own bar (it was 0.68 in the 05c pilot). Still exploratory: it is a weak,
  single-study signal, not a detector.
- When agent 3 overrides an injected value it restores the true value in 62 of
  110 cases; the majority of the 10 samples does so in 56 of 110.

---

## Robustness — manual checks and sensitivity

Independent manual review (`docs/manual_checks_claude_review.md`): on Claude's
reading the program is correct on every case — 15/15 gold (+10/10 valid skips),
15/15 scoring (6 correct / 6 wrong / 3 incomplete), 20/20 `hit`. The judge's
ground truth is a single decisive origin in **19 of 20** cases; the one
two-origin case (5%) is case 13, where agent 3 overwrote the injected value with
an error of its own (`results/results_05/flagged_two_origin.json`).

**Sensitivity** (`analyze_05.py --exclude-flagged`): removing that one case
changes **no verdict** — H1a `+0.096` PASS, H1b `+0.168` (95 quadruples) PASS,
joint PASS, H2 `+0.157` PASS, Δconf `−0.052`. Only the `strong none` cell moves
(0.655 → 0.661) and the 1/k bound (−0.087 → −0.084). The conclusions do not
depend on the contaminated case.

**Judge-origin contamination in context.** The sheet check (1/20) and the
natural-track labels (15 of 79 natural errors tagged agent-3 origin) both show
the same limitation: in a minority of cases agent 3 introduces a second error,
so the injected element is not always the unique decisive origin. The injected
track controls this by construction (one known swap); the sensitivity analysis
shows it does not drive the result.

---

## Cost

Budget cap: 6.00 USD (pre-registered). Token totals recorded in the run files:
agents (Qwen3.5-9B) 3,082,236 in / 513,252 out; entropy re-measurement
1,784,478 in / 613,895 out. The judge model (gpt-oss-120b) is billed at a
different rate and its per-call tokens were not logged in `judge.jsonl`, so the
**authoritative total is the Together AI dashboard figure** (under the 6 USD
cap). _[Together dashboard total: to be filled from the dashboard.]_

---

## What this means

On short-writing multi-agent traces, making agents **declare where each value
came from** measurably helps an LLM judge find the origin of an error — and
helps most exactly where it is hardest, when the messages are compressed. But
the mechanism is double-edged: an **honest** declaration (slip) helps, a
**wrong** declaration (confusion) leaves the judge worse off than no declaration
at all. Attributability is a property of *honest* structure, not of structure as
such.

This completes the HotpotQA (date/number comparison) block. Together with the
GSM8K pre-registrations 02–04 it forms the evidence base for the paper.
