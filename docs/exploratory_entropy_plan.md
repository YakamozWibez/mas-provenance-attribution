# Exploratory analysis: does agent 3's uncertainty predict whether its correction is right?

Written on 6 December 2026, before any sample was drawn. **Exploratory, not pre-registered:** it tests no hypothesis of pre-registrations 05b, 05c or 05, and its result will be reported as exploratory.

## Question

In the injected track, agent 3 sometimes overrides the injected value instead of propagating it. When it does, it writes either the true value (*restored*) or a value found in no input (*invented*: for example "Margaret Landon: December 31, 1900", where the true date is 7 September 1903). Can agent 3's uncertainty tell the two apart?

## Zero-cost count (already computed from the stored pilot data)

Across pilots 05b and 05c, 707 injected reruns were scored. In 93 of them agent 3 overrode the injected value for the injected entity:
- 48 restored the true value; 34 of these gave a fully right answer, and in 14 the verdict or the other value was still wrong;
- 45 wrote an invented value, and all 45 were wrong answers.

The rest propagated the injected value (582), were unreadable (21, 05b only) or wrote no value ("unknown", 11).

So when agent 3 overrides, about half of its corrections are right:

$$P(\text{true value} \mid \text{override}) = \frac{48}{93} \approx 0.52$$

## Design

- **Cases** (`selection_entropy.json`): all 93 overrides, plus 93 reruns that propagated the injected value, drawn at random (seed 20261206) in equal numbers per pilot. 186 cases.
- **Sampling:** agent 3 alone is re-run 10 times per case at temperature 0.7, on the same input it received in the pilot (agents 1–2 unchanged, injected item included), with its pilot's prompts and settings.
- **Labels:** each sample is labelled by the entity named in its verdict (or none) and the canonical value it writes for the injected entity.
- **Semantic entropy** over the labels:

$$H = -\sum_{c} p_c \log_2 p_c$$

- **Main comparison:** mean $H$ for invented against restored overrides, as a difference with a bootstrap 95% CI, and the AUROC of low $H$ as a sign of a restored value.
- **Secondary:** $H$ for propagated cases; whether the majority answer over the 10 samples restores the true value more often than the original (temperature 0) answer.
- **Cost:** about 1,860 calls to agent 3, about 0.3 USD.

## Limits stated in advance

- The cases are not independent: several come from the same question, in different conditions and pilots.
- The original answers were produced at temperature 0, while the samples are at temperature 0.7.
- A semantic-entropy approach to confabulation is known (Farquhar et al., Nature 2024). What is examined here is its use at the point where an agent overrides another agent's message.

## Decision rule (fixed before the run)

The line is pursued only if the result is promising. Here "promising" means the following.
- **Promising:** AUROC at least 0.70, and the 95% CI of H(invented) − H(restored) above zero. Then it becomes a pre-registered study of its own, on new questions, after pre-registration 05.
- **Weak:** AUROC between 0.60 and 0.70, or a CI that touches zero. Then it is reported as an exploratory note, with no further study for now.
- **Not promising:** AUROC below 0.60. Then it is reported as a null exploratory result, and the line is dropped.

## Result (6 December 2026)

Run as planned: 186 cases, each answered 10 times by agent 3 at temperature 0.7. That made 1,967 calls, including format-only retries, and cost about 0.26 USD. Outputs: `results/entropy/05b.jsonl` and `results/entropy/05c.jsonl`. Analysis: `python entropy05.py analyze --files results/entropy/05b.jsonl results/entropy/05c.jsonl`.

| Cases | n | mean $H$ (bits) |
|---|---|---|
| override, invented value | 45 | 1.554 |
| override, true value restored | 48 | 0.988 |
| propagated the injected value | 93 | 0.473 |

- **Invented against restored:** $H(\text{invented}) - H(\text{restored}) = +0.567$, 95% CI $[+0.200, +0.907]$. AUROC of low $H$ as a sign of a restored value: **0.681**.
- **Robustness (added after the run, for the non-independence named above).** A bootstrap that resamples the 48 questions with overrides, instead of the cases, gives a difference CI of $[+0.24, +0.89]$ and an AUROC CI of $[0.58, 0.78]$.
- **Majority answer over the 10 samples:** it restores the true value in 39 of 93 overrides, against 48 of 93 for the original (temperature 0) answer.

**Outcome under the decision rule: weak.** The AUROC is below 0.70, so this is reported as an exploratory note and no dedicated study follows for now.

**What it shows.**
1. When agent 3 overrides another agent's value, an invented value comes with more uncertainty than a restored one. The difference is real, but it is too small to tell the two apart case by case.
2. **When agent 3 propagates an injected error, it is the most certain of all** ($H$ = 0.47 bits). An uncertainty-based check would therefore miss the most common errors, the propagated ones (582 of 707 injected reruns). This supports attributing errors from the trace, with declared provenance, rather than from the agents' own uncertainty.
3. Sampling more answers and taking the majority does not help; it lowers the rate of restored values (39 against 48 of 93).

## Follow-up: correct natural chains (written 6 December 2026, before this run)

**Question.** Agent 3 propagates an injected error with the lowest entropy of all (0.47 bits). Is that low entropy specific to errors, or is it what agent 3 does whenever its input is consistent, true or false? If it is the latter, low entropy cannot flag propagated errors.

**Cases** (`selection_entropy_natural.json`): 93 correct natural chains (no injection), drawn at random (seed 20261207) in about equal numbers per pilot and condition. For each, agent 3 is re-run 10 times at temperature 0.7 on the input it received, with the same labels as above. The entity whose value is labelled is drawn at random.

**Prediction (Claude, accepted by the author):** the entropy of correct natural chains is as low as that of propagated errors.

**Decision rule:**
- **Confirmed:** mean $H$ of correct natural chains at most 0.70 bits, and the AUROC for telling them from propagated errors by entropy below 0.60. Agent 3 is equally certain whether its consistent input is true or false.
- **Refuted:** mean $H$ at least 0.90 bits, in the range of the overrides. Low entropy would then be specific to propagated errors, which would be worth a dedicated study.
- **In between:** reported as inconclusive.

### Follow-up result (6 December 2026)

Run as planned: 93 correct natural chains, 10 samples each, 937 calls, about 0.11 USD. Outputs: `results/entropy/natural_05b.jsonl` and `results/entropy/natural_05c.jsonl`.

| Cases | n | mean $H$ (bits) | cases with $H = 0$ |
|---|---|---|---|
| correct natural chains | 93 | 0.199 | 68 |
| propagated injected errors | 93 | 0.473 | 51 |

- **Difference:** $H(\text{correct}) - H(\text{propagated}) = -0.275$, 95% CI $[-0.440, -0.120]$. Resampling by question, added after the run, gives $[-0.445, -0.102]$.
- **Telling them apart by entropy:** taking lower $H$ as the sign of a correct chain, the AUROC is 0.602 (printed by the script as 0.398, which is the opposite orientation).

**Outcome under the decision rule: in between, so inconclusive.** The mean $H$ of correct chains (0.199) meets the first condition for "confirmed" (at most 0.70). But the AUROC of 0.602 misses the second (below 0.60), by 0.002. It is far from "refuted" (mean at least 0.90).

**What it shows.**
- **The prediction was half wrong.** Correct chains are not "as certain as" propagated errors: they are even more certain. A propagated error carries a little more uncertainty than a correct answer.
- **The difference is too small to flag errors.** Low entropy is the common case for both, and the AUROC of 0.60 is barely above chance.
- **Corrected reading of the first result.** Among the injected cases, propagated errors had the lowest entropy. Against correct chains, they are slightly less certain, but still far more certain than overrides. The defensible statement is therefore: *agent 3's own uncertainty barely separates a propagated error from a correct answer* (AUROC about 0.60). The earlier wording, "propagated errors are the most certain of all", held only among injected cases.
