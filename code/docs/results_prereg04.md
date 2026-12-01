# Results of pre-registration 04: replication, filtered ambiguity, no correct answer, performance cost

Author: Emme (independent researcher). 29 November 2026. Exploratory work in progress, not peer reviewed.

Pre-registration: `prereg/04_replication_kstar_noanswer.md`. Data, prediction and analysis output: `results/pilot4/`. The prediction (`prediction_04.txt`) was committed after the agent run and before any judge call. The analysis was run with `code/analyze_04.py` exactly as committed.

## Summary

On 400 new GSM8K problems (183 pairs for the main test):

- **Replication.** Declared sources help an LLM judge attribute misbinding (M) errors on stripped traces: +0.279 [+0.197, +0.361]. This is the third time the effect has been observed.
- **Prediction from $k$.** The effect predicted in advance from trace ambiguity $k$ was +0.300. The observed effect differs from it by −0.021 [−0.107, +0.062]: **supported**.
- **Informational or accessibility.** A filtered ambiguity measure, $k^*_B$, models a reader who also uses arithmetic and element order. It predicted a much smaller effect (+0.125). Sources helped 0.154 [+0.055, +0.250] more than that: outcome **B, accessibility**. Within the limits of $k^*_B$, sources help this judge by making already-present information usable, not only by adding information.
- **No correct answer.** Removing the correct answer from the judge's input changed neither its accuracy nor the effect of sources. A limitation of earlier studies is therefore removed.
- **Performance cost.** Structured messages with declared sources lowered task accuracy by 0.128 [0.087, 0.170] and used 71% more tokens than free messages without sources.

## 1. Design in brief

| Item | Value |
|---|---|
| Tasks | 400 new GSM8K test problems (seed 20261126); the 200 problems of pilots 1–3 excluded |
| Agents | Qwen/Qwen3.5-9B (Together), temperature 0, thinking off, 3 repetitions with majority vote; same prompts (hash `7f09f833c18153cf`) and pipeline (v6) as pilots 2–3 |
| Conditions | free or structured messages × with or without declared sources |
| Injected errors | U (fabricated value), M (misbinding); kept only if decisive |
| Judge | `openai/gpt-oss-120b`, one call per case, four runs: full or stripped traces × with or without the correct answer |
| $k$ | look-alike candidates of the injected element in the stripped view (`code/ambiguity.py`) |
| $k^*_B$ | look-alikes left after an arithmetic test and an order test (`code/ambiguity_star.py`). Defined relative to the injected error types; a cleared element is not shown to be correct in general |

## 2. Primary hypotheses (M errors, stripped view, correct answer shown, 183 pairs)

| Hypothesis | Pre-registered rule | Result | Outcome |
|---|---|---|---|
| H1: sources help (replication) | CI lower > 0 | +0.279 [+0.197, +0.361] | **replicated** |
| H2: $k$ predicts the size | CI of observed − predicted inside [−0.20, +0.20] | predicted +0.300; difference −0.021 [−0.107, +0.062] | **supported** |
| H3: informational (A) or accessibility (B) | A if the CI of observed − predicted from $k^*_B$ lies in [−0.20, +0.20]; B if its lower bound > 0 | predicted from $k^*_B$ +0.125; difference +0.154 [+0.055, +0.250] | **B** |

## 3. Secondary hypotheses

| Hypothesis | Result | Outcome |
|---|---|---|
| H4: among look-alike cases without sources, the judge does better when the order cue resolves the case | +0.071 [−0.062, +0.196] (121 vs 46 cases) | not supported |
| H5: without the correct answer, sources help more | difference of effects +0.005 [−0.077, +0.093] | not supported |
| H6: $P$(structured + sources) − $P$(free) < 0 | −0.128 [−0.170, −0.087], 400 tasks | **supported** |

Also reported under H5:
- the change in $J$ when the answer is removed (stripped, no sources): +0.000 [−0.041, +0.045];
- the effect of sources without the answer, stripped: +0.284 [+0.197, +0.366];
- the effect of sources without the answer, full traces: +0.011 [−0.016, +0.044].

Six tests in total, with no correction for multiplicity; H1–H3 are primary.

## 4. Descriptive results

### Judge accuracy (correct element), M errors

| View | Answer | free | free + sources | structured | structured + sources |
|---|---|---|---|---|---|
| full | shown | 0.969 | 0.984 | 0.980 | 0.958 |
| full | not shown | 0.938 | 0.978 | 0.969 | 0.964 |
| stripped | shown | 0.333 | 0.543 | 0.291 | 0.584 |
| stripped | not shown | 0.385 | 0.538 | 0.265 | 0.627 |

- Effect of sources on full traces, answer shown: +0.011 [−0.022, +0.044].
- U errors, effect of sources on stripped traces: +0.056 [+0.029, +0.086].
- Ambiguity without sources: 167 of 292 M cases have look-alikes ($k \ge 2$). The order cue clears the true culprit in 37 of 292 (13%).

### Agent run

| Condition | $P$ | tokens per task | tokens vs free | invalid outputs |
|---|---|---|---|---|
| free | 0.877 | 1,114 | — | 0.005 |
| free + sources | 0.805 | 1,591 | +43% | 0.050 |
| structured | 0.810 | 1,594 | +43% | 0.025 |
| structured + sources | 0.750 | 1,908 | +71% | 0.027 |

Paired differences in $P$ against free (descriptive): free + sources −0.072 [−0.110, −0.035]; structured −0.068 [−0.107, −0.028]. Part of the drop for free + sources comes from invalid outputs (5%). Baseline instability across repetitions was 0.072.

## 5. Quality checks (added after the results; exploratory)

Two defects in the pipeline were found after the analysis, while checking for artefacts. They are reported here; the pre-registered analyses are unchanged.

1. **Format tells in injected values.** When a value is swapped in (M errors), the injection sometimes carries the format of the source value. Examples:
   - "2% months" (a percentage moved into a duration);
   - "24, years" (a trailing comma);
   - a "$" sign added or removed.

   This affects 216 of 644 M errors (34%). These errors are less realistic than intended. They do not inflate the main result:
   - on stripped traces the judge does **worse** on these cases, both without sources (0.229 vs 0.342) and with sources (0.392 vs 0.651);
   - the effect of sources is present in both groups.
2. **Stripping creates spurious symbols.** Removing words turns hyphens in compound words into minus signs ("wake-up" becomes "-") and splits times such as "2:15" into "2 15". This makes stripped traces noisier than intended. It affects conditions with and without sources alike.

A manual check of 20 randomly drawn stripped M cases (seed 20261129) is in progress.

Both defects will be fixed before pre-registration 05: injected values will keep the format of the original value, and stripping will not create arithmetic symbols from words.

A further limitation concerns construct validity. Injection changes the value but keeps the element's declared source. The simulated errors are therefore "slips": the agent cites the right sentence but copies the wrong number. In a "confusion" error, the agent would cite the sentence it actually copied from, so the source would agree with the wrong value. In that case sources may not help, or may even mislead. Pre-registration 05 is planned with naturally occurring errors to address this.

## 6. Interpretation

1. **The value of declared sources for attribution is predictable from the trace.** Counting look-alikes, before any judge call, predicted the size of the effect within about two points. With pre-registration 03 this closes the question that was left inconclusive there.
2. **Sources mainly make information usable.** A reader that exploits element order could, according to $k^*_B$, resolve most look-alike cases without sources. The judge did not: it barely benefited when the order cue resolved a case (H4), and it gained far more from sources than $k^*_B$ predicts (H3). This reading depends on how $k^*_B$ is defined: it is a mechanical model of one kind of careful reader, not a measure of all the information in the trace. It is also a statement about this judge.
3. **The correct answer was not driving the results.** Removing it left accuracy and the effect of sources unchanged.
4. **Provenance has a price.** Declared sources and structure each cost about seven points of accuracy, and together about thirteen, plus 43–71% more tokens. The benefit appears only when traces lose the meaning of values. In this setting, traces with words do not lose it, and there sources added nothing.

In terms of the framing in `docs/results_prereg02_03.md` (section 4): the information-theoretic bound limits what sources **can** add, but the attribution gain observed here is largely about what a given attributor **can extract**. Both matter for designing accountable multi-agent systems.

## 7. Limitations

- One agent model, one judge, one task family (GSM8K).
- Errors are injected value errors, almost always at agent 1; reasoning errors are not covered. About a third of M errors carry a format tell, and all keep a correct declared source ("slips"; section 5).
- Words are removed artificially, with some spurious symbols (section 5); natural loss of meaning was not tested.
- $k^*_B$ models only two cues (arithmetic and order).
- The judge is told that the final answer is wrong.
- The order of the four judge runs and the use of 16 parallel workers do not affect the protocol. The judge's spending cap was raised from 2 to 6.5 USD only to pass the worst-case pre-check; actual spending stayed within the pre-registered 2 USD per run.

## 8. Next steps

- Pre-registration 05: multi-document questions (HotpotQA), with meaning lost naturally (pronouns, summaries, compact messages) rather than removed by us, naturally occurring errors, and the two defects of section 5 fixed.
- Then tool-using agents passing structured data (pre-registration 06).
- Ideas queued: a hybrid "zone + judge" attributor (a mechanical filter using sources and $k$, then the LLM chooses), and the risk of forged provenance.

## Costs

Agents 2.08 USD; four judge runs 0.78 + 1.02 + 0.78 + 1.06 = 3.64 USD; total 5.72 USD.
