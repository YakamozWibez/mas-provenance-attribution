You are an adversarial reviewer of a pre-registered experiment. The attached zip holds: the pre-registration of feasibility pilot 05b (prereg/05b_pilot_dates_numbers.md), the result of the failed pilot 05a that motivates it (results_05a_pilot.md), the code, and the outputs of a smoke test on 30 excluded development questions (results/smoke_05b/).

Read the code, not only the description. For every problem: file and function, a concrete input that triggers it, what goes wrong, and how serious it is (blocking / important / minor). Do not report style issues.

Attack at least:
1. Scoring of dates and numbers (r2/fam05.py: value_match_strict, Comparison05b.score, the matching of names by elimination). Find wrong answers scored right and right answers scored wrong.
2. The two final lines and the format-only retry (r2/pipeline05.py: merge_final_lines, run_chain05). Can the retry see or use the reference? Can it change the content of the answer? Is it applied the same way in all conditions and in the injected reruns?
3. The gold step for 05b (gold05.py, SYSTEM_05B, build with version 05b): can questions that are not date/number comparisons pass, or good ones be dropped systematically?
4. The decision to make the injected track the core and natural errors descriptive: is it justified by the smoke test, and is it disclosed correctly? Could it bias pre-registration 05?
5. The go/no-go criteria: can they all pass while the experiment is broken? Can any not be computed from the code?
6. Anything that would make a peer reviewer reject the design.

End with problems ordered by seriousness and a one-line verdict: "ready to run", "ready after fixes", or "not ready".
