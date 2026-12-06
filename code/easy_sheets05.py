"""Pilot 05c manual checks: presentation-only aids (same cases, same order, same question).
gold:  python easy_sheets05.py gold  results_05c/gold_check_30.md results_05c/gold_check_30_facile.md
score: python easy_sheets05.py score results_05c/score_check_30_flusso.md results_05c/score_check_30_facile.md
"""
import re, sys
kind, src, dst = sys.argv[1:4]
t = open(src, encoding='utf8').read()
NOTE = ("\n**Versione facilitata (solo presentazione):** stessi casi, stesso ordine, stessa domanda. "
        "{}\n")


def hl(sentence, value):
    if value and value.lower() in sentence.lower():
        i = sentence.lower().index(value.lower())
        return sentence[:i] + "**»" + sentence[i:i + len(value)] + "«**" + sentence[i + len(value):]
    toks = [x for x in re.findall(r"[A-Za-z]+|\d[\d,.]*", value) if re.search(r"\d", x) or x.lower() in
            ("january february march april may june july august september october november december one two three "
             "four five six seven eight nine ten eleven twelve twenty thirty forty fifty hundred").split()]
    for tok in sorted(set(toks), key=len, reverse=True):
        sentence = re.sub(rf"(?<![\w»]){re.escape(tok)}(?![\w«])", lambda m: "**»" + m.group(0) + "«**", sentence)
    return sentence


if kind == "gold":
    out, cur = [], None
    for line in t.splitlines():
        m = re.match(r"- \*\*(.+?)\*\* -> valore estratto: `(.*)`(.*)", line)
        if m:
            cur = m.group(2)
            fr = re.search(r"\(frase: (.*)\)$", m.group(3))
            if fr:  # skipped-question format, sentence inline
                line = line.replace(fr.group(1), hl(fr.group(1), cur))
        elif cur is not None and line.strip().startswith("- frase:"):
            pre, s = line.split("- frase:", 1)
            line = pre + "- frase:" + hl(s, cur)
        out.append(line)
    t = "\n".join(out)
    t = t.replace("Soglia: almeno 28 SI su 30.\n", "Soglia: almeno 28 SI su 30.\n" + NOTE.format(
        "Tra **» «** e' evidenziato dove il valore estratto compare nella frase: controlla che sia giusto e che "
        "appartenga alla cosa giusta."), 1)
else:
    cases = re.split(r"\n(?=## \d+\. )", t)
    out = [cases[0].replace("Soglia: almeno 28 SI su 30.\n", "Soglia: almeno 28 SI su 30.\n" + NOTE.format(
        "In ogni caso una tabella mette i valori giusti accanto alle coppie scritte dagli agenti, nell'ordine in cui "
        "le hanno scritte."), 1)]
    for c in cases[1:]:
        right = re.findall(r"- valore giusto per \*\*(.+?)\*\*: `(.*?)`", c)
        fin = re.search(r"Risposta degli agenti: `(.*)`", c).group(1)
        parts = [p.strip() for p in fin.split(";")]
        verdict, pairs = parts[0], [p.rsplit(":", 1) if ":" in p else [p, ""] for p in parts[1:]]
        rows = ["", "| | cosa | valore |", "|---|---|---|"]
        rows += [f"| giusto | {e} | {v} |" for e, v in right]
        rows += [f"| agenti | {p[0].strip()} | {p[1].strip()} |" for p in pairs]
        rows += [f"| verdetto degli agenti | {verdict} | |", ""]
        c = c.replace("\nRisposta degli agenti:", "\n".join(rows) + "\nRisposta degli agenti:", 1)
        out.append(c)
    t = "\n".join(out)
open(dst, 'w', encoding='utf8').write(t)
print("written", dst)
