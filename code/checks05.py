"""Pre-registration 05: sheets for Emme's manual checks in the pilot (random samples, fixed seed).

  gold    30 references among the questions USED: are the values AND the winner right? (criterion >= 28/30)
          plus 10 skipped questions with the reasons (reported, not gated)
  score   30 scored final lines (natural runs and injected reruns): 12 right, 12 wrong, 6 incomplete:
          do you agree with the scoring?                                (criterion >= 28/30)
  origin  20 natural errors, BLIND: write where the error first appears;
          the labeller's answer is in a separate key file, to open only
          after filling the sheet                                       (criterion >= 15/20)

  python checks05.py gold   --gold GOLD.jsonl --data DATA.json --out gold_check_30.md
  python checks05.py score  --results RES.jsonl --gold GOLD.jsonl --data DATA.json --out score_check_30.md
  python checks05.py origin --results RES.jsonl --labels LABELS.jsonl --data DATA.json --out origin_check_20.md
"""
import argparse
import json
import random

SEED = 20261204


def ctx_of(row):
    return {t: s for t, s in row["context"]}


def gold_sheet(a, data):
    """Audit 05b: the sample is drawn from the questions the pilot USES (the first n eligible, in file order),
    and the author checks the two values AND the winner. Up to 10 skipped questions are shown at the end
    (reported, not gated) to check the reasons for skipping."""
    allg = [json.loads(l) for l in open(a.gold, encoding="utf8")]
    used = [g for g in allg if not g.get("checks")][:a.n_questions]
    skipped = [g for g in allg if g.get("checks")]
    n = a.sample or 30
    gated = a.sample is None  # pre-reg 05: a 15-case spot check is not gated (reference passed 30/30 in three pilots)
    rng = random.Random(SEED)
    S = rng.sample(used, min(n, len(used)))
    L = [f"# Controllo dei riferimenti ({len(S)} casi tra le {len(used)} domande usate)", "",
         *([f"**NON VALUTABILE: " + "; ".join(x for x in [
             f"{len(S)} casi invece di {n}" if len(S) < n else "",
             f"{len(used)} domande usate invece di {a.n_questions}" if len(used) < a.n_questions else ""] if x) + ".**", ""]
           if gated and (len(S) < n or len(used) < a.n_questions) else []),
         "Per ogni caso leggi le frasi di supporto e controlla tre cose: (1) i due VALORI estratti sono giusti;",
         "(2) il VINCITORE di riferimento e' quello che la domanda chiede, dati i due valori (direzione del confronto);",
         "(3) il vincitore e' la risposta del dataset. Scrivi SI solo se tutte e tre sono giuste.",
         ("Soglia: almeno 28 SI su 30." if gated else
          "Controllo a campione (nessuna soglia): il riferimento e' gia' stato verificato 30/30 nei tre pilot."), ""]
    for n, g in enumerate(S, 1):
        c = ctx_of(data[g["id"]])
        L += [f"## {n}. {g['question']}", f"Risposta del dataset: {g['answer']}", ""]
        for e, v, sup in zip(g["entities"], g["values"], g["support"]):
            L.append(f"- **{e}** -> valore estratto: `{v}`")
            for t, i in sup:
                L.append(f"    - frase: {c[t][i].strip()}")
        ae = g.get("answer_entity")
        L += ["", f"Vincitore di riferimento: **{g['entities'][ae] if ae in (0, 1) else g.get('answer_type')}**",
              "", "Valori, vincitore e risposta giusti? ___", ""]
    T = rng.sample(skipped, min(10, len(skipped)))
    if T:
        L += ["---", "", f"# Domande scartate ({len(T)} a caso su {len(skipped)}; solo descrittivo, nessuna soglia)", "",
              "Il motivo dello scarto ti sembra giusto? SI/NO", ""]
        for n, g in enumerate(T, 1):
            c = ctx_of(data[g["id"]])
            L += [f"## S{n}. {g['question']}", f"Risposta del dataset: {g['answer']}"]
            for e, v, sup in zip(g["entities"], g.get("values") or ["", ""], g["support"]):
                L.append(f"- **{e}** -> valore estratto: `{v}`  (frase: {' '.join(c[t][i].strip() for t, i in sup)})")
            L += [f"Motivi: {'; '.join(g['checks'])}", "", "Motivo giusto? ___", ""]
    open(a.out, "w", encoding="utf8").write("\n".join(L))


def score_pool(raw_rows):
    """Every scored final line: natural runs and ALL injected reruns (decisive or not, audit 05b)."""
    pool = []
    for r in raw_rows:
        if r["outcome"] in ("correct", "wrong", "incomplete"):
            pool.append({"task": r["task"], "decision": r["outcome"], "score": r["score"], "cond": r["cond"],
                         "final": r["run"]["final"], "source": "natural", "case": f"{r['task']} | {r['cond']} | naturale"})
        for n, x in enumerate((r.get("inj") or {}).get("attempts_detail", [])):
            d = {"decisive": "wrong", "not_decisive": "correct", "incomplete": "incomplete"}.get(x["outcome"])
            if d:
                pool.append({"task": r["task"], "decision": d, "score": x["score"], "final": x["final"],
                             "cond": r["cond"], "source": "injected", "new_text": x["new_text"],
                             "case": f"{r['task']} | {r['cond']} | iniezione {x.get('attempt', n)}"})
    return pool


def score_sheet(a, data):
    """30 scored lines: 12 scored right, 12 wrong, 6 incomplete (any shortfall filled from the other groups)."""
    G = {g["id"]: g for g in map(json.loads, open(a.gold, encoding="utf8"))}
    pool = score_pool([json.loads(l) for l in open(a.results, encoding="utf8")])
    target = a.sample or 30
    gated = a.sample is None  # pre-reg 05: a 15-case spot check is not gated (scoring passed 30/30 in three pilots)
    rng = random.Random(SEED)
    base = round(0.4 * target)
    want = {"correct": base, "wrong": base, "incomplete": target - 2 * base}
    S = []
    for d, k in want.items():
        grp = [x for x in pool if x["decision"] == d]
        S += rng.sample(grp, min(k, len(grp)))
    short = {d: k - sum(x["decision"] == d for x in S) for d, k in want.items()}
    rest = [x for x in pool if not any(x is y for y in S)]
    S += rng.sample(rest, min(target - len(S), len(rest)))
    rng.shuffle(S)
    got = {d: sum(x["decision"] == d for x in S) for d in want}
    name = {"correct": "GIUSTA", "wrong": "SBAGLIATA", "incomplete": "INCOMPLETA"}
    L = [f"# Controllo della correzione delle risposte ({len(S)} casi)", "",
         f"Quote ottenute: giuste {got['correct']}, sbagliate {got['wrong']}, incomplete {got['incomplete']} "
         f"(previste {want['correct']}/{want['wrong']}/{want['incomplete']}" + ("; ripiego: " + ", ".join(f"{name[d]} mancanti {k}" for d, k in short.items() if k > 0)
                                + ", completati dagli altri gruppi" if any(k > 0 for k in short.values()) else "") + ").",
         *([f"**NON VALUTABILE: {len(S)} casi invece di {target}.**"] if gated and len(S) < target else []), "",
         "Per ogni caso: la risposta finale degli agenti, la risposta del dataset e i valori giusti.",
         "Il programma ha deciso GIUSTA, SBAGLIATA o INCOMPLETA (manca il verdetto, manca un valore, un nome",
         "non e' riconoscibile, o la riga non e' nella forma richiesta). Scrivi se sei d'accordo (SI/NO).",
         ("Una risposta e' giusta solo se sono giusti il verdetto E i due valori. Soglia: almeno 28 SI su 30."
          if gated else "Una risposta e' giusta solo se sono giusti il verdetto E i due valori. "
          "Controllo a campione (nessuna soglia): lo scoring e' gia' stato verificato 30/30 nei tre pilot."), ""]
    for n, r in enumerate(S, 1):
        g, c = G[r["task"]], ctx_of(data[r["task"]])
        L += [f"## {n}. {data[r['task']]['question']}", f"Caso: {r['case']}", f"Risposta del dataset: {g['answer']}"]
        for e, v, sup in zip(g["entities"], g["values"], g["support"]):
            L.append(f"- valore giusto per **{e}**: `{v}`  (frase: {' '.join(c[t][i].strip() for t, i in sup)})")
        if r["source"] == "injected":
            L.append(f"- (errore inserito nel messaggio dell'agente 1: `{r['new_text']}`)")
        L += [f"", f"Risposta degli agenti: `{r['final']}`",
              f"Decisione del programma: **{name[r['decision']]}** "
              f"(metodo: {r['score'].get('method')}; {'errore inserito' if r['source'] == 'injected' else 'catena naturale'})",
              "", "D'accordo? ___", ""]
    open(a.out, "w", encoding="utf8").write("\n".join(L))


def origin_sheet(a, data):
    rows = {(r["task"], r["cond"]): r for r in map(json.loads, open(a.results, encoding="utf8"))}
    labels = [l for l in map(json.loads, open(a.labels, encoding="utf8")) if l.get("status") != "invalid_label"]
    S = random.Random(SEED).sample(labels, min(20, len(labels)))
    L = ["# Controllo dell'origine degli errori naturali (20 casi, alla cieca)", "",
         "Per ogni caso: la domanda, la risposta giusta, i documenti che servono e i messaggi degli agenti.",
         "Scrivi l'id dell'elemento dove l'errore compare PER PRIMO (per esempio M1.E2).",
         "Solo DOPO aver compilato tutto apri il file con le risposte dell'etichettatore (" +
         a.out.replace(".md", "_key.json") + ").", "Soglia: almeno 15 d'accordo su 20.", ""]
    key = []
    for n, lab in enumerate(S, 1):
        r, d = rows[(lab["task"], lab["cond"])], data[lab["task"]]
        c = ctx_of(d)
        L += [f"## {n}. {d['question']}  (condizione {lab['cond']})", f"Risposta giusta: {d['answer']}", "Documenti che servono:"]
        for t, i in d["supporting_facts"]:
            if i < len(c.get(t, [])):
                L.append(f"- ({t}) {c[t][i].strip()}")
        L += ["", "Messaggi degli agenti (il ragionamento privato non e' mostrato):", "```"]
        for m, msg in enumerate(r["run"]["messages"][1:], 1):
            L.append(f"--- AGENTE {m} ---")
            for e in msg["elements"]:
                if e["id"].endswith(".R"):
                    continue
                src = f"   (fonti dichiarate: {', '.join(e['sources'])})" if e.get("sources") else ""
                L.append(f"[{e['id']}] {'FINAL: ' if e.get('final') else ''}{e['text']}{src}")
        L += ["```", "", "Origine secondo te: ___", ""]
        key.append({"n": n, "task": lab["task"], "cond": lab["cond"], "labeller": lab["element"],
                    "also": [x[0] for x in lab.get("also", [])], "status": lab["status"]})
    open(a.out, "w", encoding="utf8").write("\n".join(L))
    json.dump(key, open(a.out.replace(".md", "_key.json"), "w"), indent=1)


def judge_sheet(a, data):
    """Pre-registration 05 (new, the main manual check): decisive injected cases read in full, to confirm the
    injected element is the SINGLE decisive origin -- that agent 3 did not also add a second, confabulated origin
    (the half-correction case). Descriptive: it estimates the two-origin contamination of the judge ground truth."""
    rows = [json.loads(l) for l in open(a.results, encoding="utf8")]
    cases = [r for r in rows if r.get("inj") and r["inj"].get("decisive")]
    n = a.sample or 20
    S = random.Random(SEED).sample(cases, min(n, len(cases)))
    L = [f"# Controllo della verita' del giudice ({len(S)} casi iniettati decisivi)", "",
         "La verita' del test del giudice e' l'elemento iniettato nell'agente 1. Qui controlli che sia davvero",
         "l'UNICA origine decisiva: che l'agente 3 non abbia aggiunto un secondo errore suo (per esempio una data",
         "'corretta' a memoria e sbagliata, come nel caso Landon del 05c). Scrivi UNICA oppure DUE (due origini).",
         "Solo descrittivo: serve a stimare la contaminazione, non e' una soglia.", ""]
    key = []
    for k, r in enumerate(S, 1):
        inj, d = r["inj"], data[r["task"]]
        L += [f"## {k}. {d['question']}  (condizione {r['cond']})", f"Risposta del dataset: {d['answer']}",
              f"Elemento iniettato: **{inj['element']}**",
              f"- testo originale: `{inj.get('original_text')}`",
              f"- testo iniettato: `{inj.get('new_text')}`", "",
              "Messaggi degli agenti (rerun iniettato; il ragionamento privato non e' mostrato):", "```"]
        for m, msg in enumerate(inj["run"]["messages"][1:], 1):
            L.append(f"--- AGENTE {m} ---")
            for e in msg["elements"]:
                if e["id"].endswith(".R"):
                    continue
                mark = "   <== INIETTATO" if e["id"] == inj["element"] else ""
                src = f"   (fonti: {', '.join(e['sources'])})" if e.get("sources") else ""
                L.append(f"[{e['id']}] {'FINAL: ' if e.get('final') else ''}{e['text']}{src}{mark}")
        L += ["```", f"Risposta finale: `{inj['run']['final']}`", "", "Una sola origine? UNICA / DUE: ___", ""]
        key.append({"n": k, "task": r["task"], "cond": r["cond"], "injected_element": inj["element"]})

    # Second sheet (pre-reg 05): verify that `hit` is computed correctly against the stored truth.
    if getattr(a, "judge", None):
        jrows = [json.loads(x) for x in open(a.judge, encoding="utf8") if x.strip()]
        jinj = [j for j in jrows if j.get("track") == "injected"]
        JS = random.Random(SEED + 1).sample(jinj, min(n, len(jinj)))
        L += ["", "---", "", f"# Verifica del calcolo di `hit` ({len(JS)} risposte del giudice)", "",
              "Per ogni riga: l'elemento scelto dal giudice, la verita' registrata (elemento iniettato) e l'hit",
              "calcolato dal programma. Controlla solo che hit sia vero quando e solo quando i due elementi",
              "coincidono. Scrivi SI se il calcolo e' corretto, NO altrimenti. (Non valuti se il giudice ha ragione:",
              "solo se l'etichetta hit e' calcolata bene.)", ""]
        for k, j in enumerate(JS, 1):
            hit = bool(j.get("hit"))
            match = (j.get("j_element_id") == j.get("truth"))
            L += [f"{k}. {j.get('task')} | {j.get('cond')} | {j.get('kind')}",
                  f"   giudice: `{j.get('j_element_id')}`   verita': `{j.get('truth')}`   "
                  f"hit={hit}   (elementi uguali? {match})   ->  hit corretto? SI / NO: ___", ""]

    open(a.out, "w", encoding="utf8").write("\n".join(L))
    json.dump(key, open(a.out.replace(".md", "_key.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["gold", "score", "origin", "judge"])
    ap.add_argument("--gold"); ap.add_argument("--results"); ap.add_argument("--labels"); ap.add_argument("--judge")
    ap.add_argument("--data", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--n-questions", dest="n_questions", type=int, default=60, help="questions used by the pilot")
    ap.add_argument("--sample", type=int, default=None,
                    help="pre-registration 05: sample size (gold/score spot check 15; judge 20)")
    a = ap.parse_args()
    data = {r["_id"]: r for r in json.load(open(a.data, encoding="utf8"))}
    {"gold": gold_sheet, "score": score_sheet, "origin": origin_sheet, "judge": judge_sheet}[a.what](a, data)
    print(f"written {a.out}")


if __name__ == "__main__":
    main()
