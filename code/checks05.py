"""Pre-registration 05: sheets for Emme's manual checks in the pilot (random samples, fixed seed).

  gold    30 gold values: are the extracted values right?               (criterion >= 28/30)
  score   30 scored final answers, 15 marked right and 15 marked wrong:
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
    G = [json.loads(l) for l in open(a.gold, encoding="utf8")]
    G = [g for g in G if not g.get("checks")]
    S = random.Random(SEED).sample(G, min(30, len(G)))
    L = ["# Controllo dei valori giusti (30 casi)", "",
         "Per ogni caso leggi le frasi di supporto e controlla che i due VALORI estratti siano giusti e completi.",
         "Scrivi SI o NO. Soglia: almeno 28 SI su 30.", ""]
    for n, g in enumerate(S, 1):
        c = ctx_of(data[g["id"]])
        L += [f"## {n}. {g['question']}", f"Risposta del dataset: {g['answer']}", ""]
        for e, v, sup in zip(g["entities"], g["values"], g["support"]):
            L.append(f"- **{e}** -> valore estratto: `{v}`")
            for t, i in sup:
                L.append(f"    - frase: {c[t][i].strip()}")
        L += ["", "Valori giusti? ___", ""]
    open(a.out, "w", encoding="utf8").write("\n".join(L))


def score_sheet(a, data):
    G = {g["id"]: g for g in map(json.loads, open(a.gold, encoding="utf8"))}
    rows = [json.loads(l) for l in open(a.results, encoding="utf8")]
    rows = [r for r in rows if r["outcome"] in ("correct", "wrong")]
    rng = random.Random(SEED)
    ok = [r for r in rows if r["outcome"] == "correct"]
    ko = [r for r in rows if r["outcome"] == "wrong"]
    S = rng.sample(ok, min(15, len(ok))) + rng.sample(ko, min(15, len(ko)))
    rng.shuffle(S)
    L = ["# Controllo della correzione delle risposte (30 casi)", "",
         "Per ogni caso: la risposta finale degli agenti, la risposta del dataset e i valori giusti.",
         "Il programma ha deciso GIUSTA o SBAGLIATA. Scrivi se sei d'accordo (SI/NO).",
         "Una risposta e' giusta solo se sono giusti il verdetto E i due valori. Soglia: almeno 28 SI su 30.", ""]
    for n, r in enumerate(S, 1):
        g, c = G[r["task"]], ctx_of(data[r["task"]])
        L += [f"## {n}. {data[r['task']]['question']}", f"Risposta del dataset: {g['answer']}"]
        for e, v, sup in zip(g["entities"], g["values"], g["support"]):
            L.append(f"- valore giusto per **{e}**: `{v}`  (frase: {' '.join(c[t][i].strip() for t, i in sup)})")
        L += [f"", f"Risposta degli agenti: `{r['run']['final']}`",
              f"Decisione del programma: **{'GIUSTA' if r['outcome'] == 'correct' else 'SBAGLIATA'}** "
              f"(metodo: {r['score'].get('method')})", "", "D'accordo? ___", ""]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["gold", "score", "origin"])
    ap.add_argument("--gold"); ap.add_argument("--results"); ap.add_argument("--labels")
    ap.add_argument("--data", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = {r["_id"]: r for r in json.load(open(a.data, encoding="utf8"))}
    {"gold": gold_sheet, "score": score_sheet, "origin": origin_sheet}[a.what](a, data)
    print(f"written {a.out}")


if __name__ == "__main__":
    main()
