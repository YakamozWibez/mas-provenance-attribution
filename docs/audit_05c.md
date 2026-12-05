# External audit of pilot 05c (before the pre-registration was committed)

Auditor: ChatGPT, given a zip copy of the repository with the 05c changes, the 05b pilot data and the 05c smoke test (no paid calls; the zip was copied into the auditor's working folder, no other access). One round, on the changes only, 5 December 2026. Verdict: **ready after fixes**.

## What the auditor confirmed

- **Tests:** all four test suites pass (268 checks).
- **05b unchanged:** rescored with the 05b code, pilot 05b gives back its stored outcome for all 719 answers (360 natural, 359 injected).
- **The replay as declared:** of the 25 incomplete injected reruns of pilot 05b, 22 become wrong answers and 3 stay incomplete (a missing value); no natural run changes.
- **The smoke test as declared:** natural runs 96/96 correct; 95 decisive injections out of 107 attempts; 84 reruns with a plain `neither`; 2 real omissions, both in `strong+prov` (2/18). The pre-registration names this risk.

## Blocking findings (each reproduced, fixed and covered by a regression test in `code/tests05c.py`)

| # | Finding | Reproduced | Fix |
|---|---|---|---|
| 1 | **A tie could score correct.** `Both share Morgan Llywelyn's date of birth; they were born on the same day; …` with the two reference values was scored correct: the scorer found the winner's name in the verdict. The same held for `Same as Lyon` (in 05b too, never observed in its data). | yes | In 05c, a no-winner verdict names no winner, even when it contains a name. It is a wrong answer. |
| 2 | **A third pair could disappear.** In `Neither; Morgan Llywelyn: unknown; <pair>; <pair>`, the parser dropped the first pair as an explanation: the line skipped the retry and counted as complete. In a simulation at the threshold, this one classification turns C4 from 7/60 (fail) to 6/60 (pass). | yes | An explanation part may not contain a colon. Such a line stays outside the grammar (retry, then incomplete). |
| 3 | **Initials could override an explicit name.** `RJ (Rachel Jones)` was read as Robert Jordan, because the bracket was removed before reading the initials. | yes | A written name with a bracket is never read as a shortened name. Initials without a bracket (`RJ`, `4 WTC`, `UCSF`) are still read. |

## Non-blocking

- **Retry count.** The report counted a value change in two retries whose lines were identical (`missing` / `missing`). Fixed: the same text is not a change (`run05.py: mark_retry`; this is a descriptive line of the report, in 05b too).

## After the fixes

All suites pass (`tests05c.py` 32, `tests05b.py` 117, `tests05.py` 93, `tests.py` 32). The prompts are unchanged (agents `f2810fec2405880e`). Pilot 05b rescored with the 05b code: 719 of 719 stored outcomes. The replay (22 of 25) and the smoke-test numbers are the same as before the fixes. Following the rule fixed before the audit, the pre-registration is committed without a second round.
