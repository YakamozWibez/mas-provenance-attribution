# Audit 05 — main-study pre-registration

One external round (ChatGPT), given a zip copy of the repository only (`mas-provenance-attribution_REGISTRATO_3957128.zip`), no other access, no paid calls. It read `prereg/05_main_study.md` and `code/analyze_05.py` in full and ran the test suites. **The 05 study had not been run** — the zip holds only the pilot results, no main-study judge output — so every fix below is **pre-data**. Fixes applied in the amendment dated 8 December 2026; the registration itself (commit `3957128`) is unchanged, the amendment is a later commit.

## Blocking — fixed with a regression test

1. **H1b could pass below the 91-quadruple threshold, and on the wrong sample.** `h1b()` computed a difference of **marginal** means (strong effect over strong-paired questions minus normal effect over normal-paired questions), which can mix different question sets, and `report()` printed PASS whenever the CI lower bound exceeded 0, ignoring the registered rule "below 91 quadruples → inconclusive". The auditor reproduced the failure: 90 quadruples with interaction +1 printed PASS; and 91 quadruples with interaction 0 plus 59 strong-only questions printed +0.393 PASS, the signal coming entirely from composition.
   **Fix.** `h1b_quadruples()` now computes the **within-quadruple** DiD ($d_{\text{strong}} - d_{\text{normal}}$ on questions decisive in all four conditions). `h1b_verdict()` returns *inconclusive* below 91 quadruples. `report()` prints the quadruple count and a separate **joint** verdict (H1a and H1b). The pre-amendment marginal estimate is kept, labelled *sensitivity, not gated*. Regression tests in `tests05.py` reproduce all three counterexamples (90 → inconclusive; 91 → pass; composition → within-quadruple DiD ~0 while the old marginal would have been 0.393).

2. **Report crash on a non-estimable contrast.** `fmt()` formatted `None` and raised. **Fix.** `fmt()` returns "n/a (not estimable)"; a test covers it. `collect()` now also reports duplicate keys and rows missing `hit`.

3. **`checks05.py judge` rejected the registered `--judge` argument and lacked the hit sheet.** **Fix.** `--judge` added; the sheet now has a second section listing the judge's element, the stored truth and the computed `hit` for the author to verify. The `score_flow05.py` step was dropped from the registered command — the judge sheet already carries the chain flow.

4. **Sensitivity re-run was promised but had no entry point.** **Fix.** `analyze_05.py --exclude-flagged` re-runs the primaries with the manually flagged two-origin cases removed and appends the result.

## Pre-registration corrections (code was right, the text was not)

- **Slip/confusion sources are controlled, not the agent's own.** `inject05()` builds the slip/confusion sources from the gold supporting facts on the injected element; the judge sees those, not the agent's spontaneous citation (they differ in 83 of 162 decisive injections with sources in 05c; 28 of those the agent left empty). The definition and the "What is new" framing now say so; so H1a/H1b/H2 test attribution with a **controlled** citation, not the reliability of spontaneous citations.
- **"Decisive" overstated.** The rule checks only complete + scored-wrong from a previously-correct chain, not "wrong in the intended way". In 05c, 24 of 317 decisive reruns are not cleanly single-origin (19 write a third value, 5 restore the true value). The definition is corrected; the manual check estimates the contamination and the sensitivity re-run removes flagged cases.
- **Entropy overrides excluded omissions.** `classify_attempt()` called any digitless placeholder ("unknown", "missing", "[Not in context]", "Lower") an *invention*, shifting 48/93 → 48/104 against the pilot note. **Fix.** A digitless value is now classified *omission* and excluded from overrides; the AUROC direction is fixed in advance (low $H$ → restored/correct); the CI is described as resampled **by case**, matching the note and the code.
- **Reduced manual check rests on two pilots.** 05a did not run the gold/scoring checks; 05b and 05c did (30/30). The text now says two, not three.
- **Power.** The sample-size paragraph now uses the reconstructed 05c yield (40 of 60 complete quadruples, 0.67), which gives ~100 quadruples at 150 questions, above the 91 needed.

## Descriptive items (reported, non-blocking)

The light-level slip effect is now printed; the 1/k result is a table (not a plot); the natural-track denominator uses the label file; the descriptive $k$ is the value stored by the judge. The train/dev drift is listed as a limitation with a promised 05c↔05 descriptive comparison (yields, quadruples, $k$, date/number mix).

## Confirmed sound (no change)

The cluster bootstrap resamples questions correctly (the auditor reproduced H1a's estimate 0.1111 and CI [−0.5000, +0.7143] independently). The two-primary multiplicity reasoning holds (two one-sided 0.025 tests → familywise ≤ 0.05; the joint claim needs both). `ids_05.txt` has 330 distinct ids, no overlap with the 454 excluded ids, and its SHA-256 matches the pre-registration. The 91-quadruple arithmetic is correct.

## Tests after the amendment

`python tests05.py` (new: F1 regression, fmt-None, entropy omission), `python tests.py`, `python tests05b.py`, `python tests05c.py` — all pass, 0 failures.
