# External audit of pre-registration 05a

Reviewer: ChatGPT, with the adversarial prompt below, on 3 December 2026, in two rounds, before the pre-registration was committed. Round 1 found problems 1–5; after the fixes, round 2 found problem 6 and gave the verdict "ready after fixes". After the fix and a final check, the verdict was "ready to run". Input: `prereg_05a_pilot.md`, the code of pre-registration 05 and `docs/results_prereg04.md`.

## Prompt

```
You are an adversarial reviewer of a pre-registered experiment. Your job is to find problems, not to praise. The attached files are: the pre-registration of a feasibility pilot (prereg_05a_pilot.md), the code that will run it (Python), and the earlier results it builds on (results_prereg04.md).

Read the code, not only the description. For every problem you report, give: the file and function (or line), a concrete example input that triggers it, what goes wrong, and how serious it is (blocking / important / minor). If you are not sure, say so and say what would settle it. Do not report style issues.

Attack at least these points:

1. Answer scoring (r2/fam05.py: value_match, name_match, verdict_ok, score). Find inputs where a wrong answer is scored right, or a right answer is scored wrong. Think of dates, approximate dates ("c. 953"), ranges, units, number words, negations, synonyms, aliases, partial names, yes/no phrased in other ways.
2. Injection (r2/pipeline05.py: locate, in_format_of, inject05). Can the injected value leave a format tell (a sign that gives it away), replace the wrong span, or produce a text that is not what was intended? Are slip and confusion cases built as described?
3. Leaks to the judge (judge05.py, render). Is there anything in what the judge sees that reveals the culprit or the correct answer, other than what the design intends?
4. Origin labelling (label05.py). Can an origin be "confirmed" by the replay even if it is not the real origin? Can a real origin fail confirmation for reasons unrelated to it? Is the slip/confusion classification correct?
5. Pilot criteria (prereg_05a_pilot.md, table). Can every criterion pass while the experiment is still broken? Is any criterion impossible to compute from the code as written?
6. Independence of the pilot. Is there any way the pilot, as specified, lets the authors see or tune the effect of declared sources before pre-registration 05?
7. Anything else that would make a reviewer at a peer-reviewed venue reject the design.

End with a list of the problems ordered by seriousness, and a one-line verdict: "ready to run", "ready after fixes", or "not ready".
```

## Reviewer's messages

The reviewer worked in Italian. Below are its messages as the author passed them on to Claude (the assistant that wrote the code), copied verbatim; omissions are marked [...]. The reviewer's first, longer report is summarised in its own words in the round 1 message; the problems found, verified and fixed are in the table at the end.

### Round 1

> Sì. Quelli che hai copiato sono tre problemi da correggere prima di lanciare il pilot 05A. In pratica, i fix sono questi.
>
> 1. Correggere il modo in cui si valuta la risposta. Se il riferimento è `12 marzo 1950` e l’agente scrive `12 aprile 1950`, il programma deve segnare errata. Se l’agente scrive solo `FINAL:` e lascia la riga vuota, deve segnare risposta assente. Partirei da qui, perché questa decisione stabilisce quali casi entrano nel resto dell’esperimento.
> 2. Correggere il modo in cui si conferma l’origine. Se il valutatore propone di correggere due passaggi insieme e la risposta finale diventa giusta, il programma deve registrare «la correzione congiunta ha funzionato». Per attribuire l’errore al primo passaggio, bisogna verificare separatamente che lì compaia già l’errore e provare la sua correzione da sola. Nel nostro esempio, il primo passaggio era corretto fin dall’inizio.
> 3. Controllare le fonti nelle due versioni dell’errore. Nello slip, la citazione deve portare alla frase con il valore originale. Nella confusion, deve portare alla frase da cui è stato preso il valore sbagliato. Se il giudice riceve due messaggi identici, il programma deve segnalare «coppia indistinguibile» e tenerne conto quando riporta quante coppie permettono davvero il confronto.
>
> Il riepilogo precedente era parziale. Prima della run ci sono altri due controlli tecnici importanti: verificare che esistano due valori di riferimento, uno per ciascuna entità, e che l’iniezione modifichi davvero l’entità e la porzione di testo previste. L’ordine pratico è quindi prima i riferimenti e lo scoring, poi l’attribuzione e le iniezioni.

### Round 2

> Verdetto: `ready after fixes`. Il 05A ha ancora una correzione da fare prima del commit e del pilot: quando il programma individua l’anno da modificare, deve sostituirlo nel punto esatto in cui l’ha trovato.
> La verifica è semplice: `scheda 11950, nato nel 1950` deve diventare `scheda 11950, nato nel 1932`. Aggiungerei questo caso ai 66 test esistenti. Quando passano tutti, procederei con il commit e poi con il pilot di fattibilità.

### Final check

**Reviewer (before the fix had been checked):**

> Nell’ultima versione che ho controllato, il programma doveva cambiare l’anno in `scheda 11950, nato nel 1950`, ma cambiava il numero di scheda. [...] Puoi verificare che `scheda 11950, nato nel 1950` diventi `scheda 11950, nato nel 1932`? [...] Se ora passa anche questo test, per me possiamo congelare la 05A e procedere al caricamento.

**Reviewer, after reading the final `tests05.py`:**

> Sì, il test che avevamo chiesto adesso c’è e controlla esattamente il difetto. In `tests05.py`, alle righe 208–231, prende `card 11950, born 1950`, chiama la funzione di iniezione usata dal pilot e pretende che il risultato sia esattamente `card 11950, born 1932`. Se cambia il numero di scheda, il test fallisce.
> Verdetto su questo punto: il test è corretto. Ho potuto leggerlo, ma non verificarne l’esito sulla versione finale. Per chiudere basta una di queste due cose: allegare `code/r2/pipeline05.py`, oppure incollare dalla tua esecuzione le due righe `OK` con `audit 6` e la riga finale `failures: 0`.

**Output run by the author on his own computer** (`python tests05.py | grep -E "audit 6|failures"`), passed to the reviewer:

```
OK   audit 6: the year is found as a whole number, not inside 11950
OK   audit 6: 'card 11950, born 1950' becomes 'card 11950, born 1932'
failures: 0
```

**Reviewer, final verdict:**

> Verdetto: `ready to run` per il pilot di fattibilità 05A.
> L’output che hai incollato conferma che il numero di scheda `11950` resta intatto e che cambia solo l’anno di nascita, da `1950` a `1932`. Entrambi i test passano e la suite termina con `failures: 0`. Il rilievo sull’iniezione è chiuso per la versione che hai eseguito in `r2_pipeline_v6`.
> Puoi ora fare il commit della stessa versione testata, insieme alla preregistrazione e all’audit integrale, e poi avviare il pilot.

## Problems found and what was done

| # | Problem (as reported) | Verified? | Fix | Regression test |
|---|---|---|---|---|
| 1 | Scoring: "12 April 1950" accepted for "12 March 1950" (numbers compared, month ignored); an empty `FINAL:` line scored as a wrong answer instead of a missing one | Yes, reproduced | Full dates must agree in day, month and year; a written month must be the gold month; an empty final line is a missing answer | `audit 1` (5 tests) |
| 2 | Origin: a joint correction of two elements could confirm as origin an element that was already correct | Yes | Confirmed only if the origin alone fixes the answer; "confirmed jointly" only if the joint correction works and the correction without the origin does not; an element listed before the origin is rejected | `audit 2` (4 tests) |
| 3 | Slip and confusion: declared sources were the agent's own, not necessarily the sentence with the original value (slip) or with the injected value (confusion); identical pairs not flagged | Yes | Both citations are set by us and checked against the sentences; identical pairs are marked "indistinguishable" and counted | `audit 3` (5 tests) |
| 4 | Gold: a record with fewer than two values passed the checks | Yes | Exactly two non-empty values for two distinct entities are required | `audit 4` (2 tests) |
| 5 | Injection: no check that the modified item is about the intended entity and that the intended span changed | Yes | Items naming only the other entity are skipped; the original and new text are recorded | `audit 5` (3 tests) |
| 6 | Injection (round 2): the year was found in the right place but replaced at its first occurrence, so "card 11950, born 1950" became "card 11932, born 1950" | Yes, reproduced | The value is replaced exactly at the position where it was found | `audit 6` (2 tests; the second fails on the old code) |

All tests: `python tests05.py` (68 tests, 0 failures) and `python tests.py` (pre-registrations 01–04, unchanged, 0 failures).
