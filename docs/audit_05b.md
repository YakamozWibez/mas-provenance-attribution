# External audit of pilot 05b (before the pre-registration was committed)

Auditor: ChatGPT, given zip copies of the draft pre-registration, the code and the smoke-test outputs (no repository access, no paid calls). Three rounds on 4 December 2026, all with the verdict **ready after fixes**. Each round was run in a new chat on the code corrected after the previous one. Before round 3 the author fixed a stopping rule: if round 3 found blocking problems, they would be fixed and the pre-registration committed without a fourth round.

Each finding was reproduced on the audited code before it was fixed. The fixes of the scoring, the reference checks, the injection, $k$, the retry count, the evaluability lines of the run report (C1–C5) and judge readability have regression tests in `code/tests05b.py` (117 tests), which encode the auditor's counterexamples. The manual sheets (`checks05.py`) and the cost script (`costs05.py`) were checked by a full run with mock models, not by unit tests. The prompts were not changed in any round, so the prompt hashes stay the same. Fixes that would change pre-registration 05a's code paths (`in_format_of`, `k_lookalike`) are switched on for 05b only, so 05a stays reproducible.

## Round 1

### Blocking findings

| # | Finding (auditor) | Reproduced | Fix |
|---|---|---|---|
| 1 | **Scoring can flip an outcome.** `-3` accepted for `3`; `3.1` for `1.3`; `5 miles` for `5 km`. `3.50` rejected for `3.5`; `1950-03-12` rejected for `12 March 1950`. `Lyon; Paris: 1801; Tokyo: 1795` accepted (Tokyo's value given to Lyon by elimination). | yes, all | New number reader for 05b (`nums_strict`): signs, decimals, thousands only in groups of three, million/billion, no number glued to letters. Conflicting units are wrong. ISO dates are read. Elimination restricted (tightened again in round 2). |
| 2 | **The reference winner is not checked.** A gold model that says `thing_1` (Paris) when the dataset answer is Lyon passes the checks; every condition is then scored against the wrong winner, and a check of the two values alone cannot see it. | yes | `gold05.py --version 05b` checks the winner against the dataset answer's name and against the direction of the comparison applied to the values (refined in round 2). The author's manual check covers values **and** winner. |
| 3 | **Judge readability passes with no location.** `{"agent": 2}` and `M9.E999` count as readable; 30 such answers give 30/30. | yes | Readable only if the element exists among the agents' items shown to the judge (not M0, not reasoning) and belongs to the agent named (refined in round 2). `judge.py` (pre-registrations 01–04) is unchanged. |

### Other findings

| Finding | Reproduced | Change |
|---|---|---|
| The format-only retry can change the content; calling it a typographic fix claims a guarantee the code does not give. | yes (by reading the code) | The pilot measures the answer with at most two attempts; changes are counted (refined in round 2). |
| The form check and the scoring disagree (`Lyon; Paris: ; Lyon: ` fails the form but is scored wrong; a third pair fails the form but is scored right). | yes | A line that fails the form check is incomplete, never right or wrong. |
| Selection: `Model X100` can pass as a number; ordinals written in words are skipped. | yes | Numbers glued to letters do not count. Ordinals in words remain excluded (declared limit). |
| $k$ in `strong` comes from an instruction to omit names, and $k$ alone does not bound the judge at $\frac{1}{k}$. | — (interpretation) | The pre-registration states what $k$ measures and what it does not. |
| C1 divided by correct natural runs, not by questions used. | yes | C1 = decisive / questions used, per condition. |
| C2: a pair with both defects counted twice. | yes | Each pair counted once. |
| C4/C5: denominators unclear; incomplete undercounted. | yes | Numerator and denominator printed, natural and injected separately. |
| C6: sample drawn beyond the 60 used; skipped questions not looked at. | yes | Sample from the 60 used, plus 10 skipped questions (reported, not gated). |
| C7: injected reruns scored "not decisive" were not stored. | yes | Every injected rerun is stored (`attempts_detail`); the score sheet draws from natural runs and all reruns. |
| C9: costs of gold, labeller and replays not in the files. | yes | Tokens recorded for every call; `costs05.py`; the provider's usage page is the reported figure. |

## Round 2

| # | Finding (auditor) | Reproduced | Fix |
|---|---|---|---|
| 1a | **Reference not checked against its sentence.** A gold value `12 April 1950` for a sentence with `12 March 1950` passed (the fallback found day and year); `−3 m` passed against `3 m`. | yes | 05b: `value_in_sentence`. A full date must be a date of the sentence; every number (with sign), month and unit of the value must be in the sentence. |
| 1b | **Winner check ignored units and title words.** 900 m judged larger than 1 km; "Last Night" in a title cancelled "first". | yes | Units converted before comparing; different dimensions or a unit on one side only are "incomparable". The direction is read after removing the two names from the question. Contradiction, tie, incomparable and undecidable are recorded separately; each skips the question. |
| 1c | A value that is a range or list passed ("some number" is weaker than one quantity). | yes | `single_quantity`: one full date, month and year, year, or exactly one number. |
| 2a | **The injected value was truncated and its source still validated.** Injecting 3.5 in place of 2 wrote `3`, the confusion source (holding 3.5) passed the check, and the rerun counted as decisive; `−3` written as `3`. | yes, on the full injection path | 05b: plain numbers keep sign and decimals; the value written must be scored as the injected value and not as the original, else the attempt is dropped; the confusion source must hold **the value written**. |
| 2b | **$k$ treated `3.5` and `35`, or `-3` and `3`, as the same item.** | yes | 05b: look-alikes must also have the same numbers, with sign and decimals. |
| 3a | **A shared word was enough for elimination** (`New York Rangers` accepted for `York City`). | yes | An unmatched name is accepted only if the task's text names it (question, or that entity's supporting sentences, and not the other entity's). |
| 3b | **Two exact names matched both entities** (`Police Academy` / `Police Academy 2` scored incomplete; the verdict too). | yes | One-to-one assignment with exact names first, for the values and for the verdict. |
| 3c | Number words above twenty not read (`thirty`, `forty`). | yes | Number words up to ninety-nine and "N hundred". |
| 3d | Grammar looser than declared (alternating form, extra parts accepted). | yes | Strict grammar: exactly three parts; pairs split at the last colon. |
| 3e | `12,34` read as 12; `5 seconds` accepted for `5 minutes`; `not 12 March 1950` accepted; a full date followed by another year accepted. | yes, all | Malformed numbers are wrong; time units and currencies added to the unit list (dimensions compared); negation checked first; a full date may hold no other number. |
| 3f | C4 should show why lines are incomplete. | — | The report gives `incomplete_form` and `incomplete_names` next to each C4 count. |
| 4a | **Criteria computed on an incomplete sample.** With 2 eligible questions, the report printed C1 2/2 = 1.000; zero denominators; sheets titled "30 cases" with fewer. | yes | The report checks 60 questions × 6 conditions, one row each, and prints "NOT EVALUABLE" otherwise. Zero denominators, short sheets and fewer than 30 judge cases are marked not evaluable. The pre-registration adds "not evaluable" as an outcome. |
| 4b | C8: `Agent 2: M1.E1`, or `{"agent": "two", ...}`, counted readable. | yes | The agent the judge names is read separately (JSON field or "Agent N"); it must be 1–3 and own the element. |
| 4c | C7: fallback when a group is short not shown; attempts not identified. | yes | The sheet prints the shares obtained and the fallback; each case shows question, condition and attempt number. |
| 4d | C9: `costs05.py` on a missing directory printed 0 USD. | yes | A missing output file is an error. The runner's cap covers the agents only (stated). |
| 4e | The pre-registration said every criterion is in the run report. | yes | Corrected: C1–C5 run report, C6–C7 sheets, C8 judge output, C9 provider. |
| 5 | Retry count: values swapped between the entities with the same verdict were not counted. | yes | Compared entity by entity: verdict changed and value changed, counted separately. |
| 6 | The claim that every fix has a unit test was too broad; the draw procedure should be documented. | yes | This record states what is unit-tested and what was checked by a mock run; the draw (`random.Random(20261207).sample(sorted(pool), 130)`) is in the pre-registration. |

## Round 3

All round-2 fixes were confirmed: the counterexamples, the mock full path, 98/98, 93/93 and 32/32 tests. The auditor also reproduced the draw and checked the package byte for byte.

| # | Finding (auditor) | Reproduced | Fix |
|---|---|---|---|
| 1a | **Gold month and year from two different dates** (blocking). For Susan Oliver (February 13, 1932 - May 10, 1990), a gold value `May 1932` passed, and the stored right answer became wrong. | yes, on the real sentence | A month and year must be written together in the sentence, either in a full date or as "Month YYYY". |
| 1b | **Ties and incomparable units passed when no direction word was present** (blocking). `2005 / 2005` on "around longer", and `2 km / 3 kg`, passed when the dataset name confirmed the winner. | yes | Comparability and ties are checked first, whatever the direction or the name says. |
| 2 | **The injection left part of the original date** (blocking). The Sacred Planet item `April 22, 2004` became `April 22, 2013`; the cited source holds only `2013`, yet `source_check` was ok. | yes, on the stored chain with mock downstream agents | In 05b the whole date expression that contains the matched value is replaced (the item becomes `2013`). The confusion and slip sources must hold every component of the written value in one expression. |
| 3 | **Names from the supporting sentences** (blocking). `Sam Raimi` (the director, named in the film's sentence) was accepted for the film. A birth name (`Steven Victor Tallarico`) was accepted in the values but not in the verdict. | yes, on the real sentences | One association for values and verdict. A different name is accepted only if the question names it, or if it is exactly the dataset answer for the winner. Other names from the documents give `incomplete_names`, in the values and in the verdict alike. |
| 4 | Parser: a verdict `John Wick: Chapter 2` was rejected as a pair; `Batman (1989 film)` and `Batman (1966 film)` were not told apart. | yes | A verdict with a colon and a number is accepted if it is exactly one of the written names. Exact names with qualifiers come first in the assignment. |
| 5 | C8: `Agent 2: {"element": "M1.E1"}` passed (the text before the JSON was ignored). | yes | When the JSON has no agent field, "Agent N" in the rest of the answer is read. |
| 6 | The three-part grammar on the smoke test: 6 of the 84 stored decisive reruns become `incomplete_form` ("Neither; <explanation>; …"), 3 of them in the 13 `normal+prov` reruns. | yes | Not blocking (the auditor's verdict). The retry, which these lines did not trigger in the smoke test, will be triggered in the pilot. The pre-registration reports this. |
| 7 | The retry comparison per entity does not use the scorer's alias fallback. | — | Descriptive statistic only; left as a declared limit. |

**Found while checking the round-3 fixes.**
- **A first version of fix 3 was too broad.** It counted every verdict that names neither thing as incomplete, which turned 12 more stored decisive reruns into incomplete ("They are the same age", "Cannot determine"). It was narrowed before this commit: only a name written in the documents or the question gives `incomplete_names`; any other verdict is wrong.
- **An older error, present in every earlier version.** The mock full run showed that a verdict written as the dataset answer's own form ("Jorge Leal Amado de Faria" for Jorge Amado) was scored wrong. It is now accepted. Rescoring the smoke test with the committed code still gives 95 / 1 / 0 for natural chains, and 77 decisive, 1 not decisive, 6 incomplete for the 84 stored decisive reruns.

## Smoke test: stored vs rescored

- **Natural chains** (correct / wrong / incomplete): stored 85 / 5 / 6. Rescored with the code after either round: 95 / 1 / 0. The auditor's rescoring matched in both rounds.
- **Injected reruns:** of the 84 stored as decisive, 83 stay decisive after round 1, and 77 after rounds 2 and 3.
  - One rerun, *Sacred Planet*: agent 3 restored the right year.
  - Six reruns: "Neither" plus an extra explanatory part. These are outside the strict grammar, so they are now incomplete. In the pilot such lines trigger the format-only retry, which did not exist under this grammar when the smoke test was run.

The pre-registration reports the stored and rescored numbers separately.

## Not changed

- The design choice to make the injected track the core, which the auditor considered justified and declared.
- The development questions are disjoint from the 130 candidates, and the draw was reproduced exactly (checked by the auditor).
