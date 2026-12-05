"""Pilot 05b: score sheet with the flow of the chain (agent messages; injected item before/after).
Regenerates results/pilot05b/score_check_30_flusso.md from score_check_30.md (same cases, same order):
  python score_flow05.py results_05b/cmp_Qwen-Qwen3.5-9B.jsonl results_05b/score_check_30.md results_05b/score_check_30_flusso.md
"""
import json, re, sys
rows_path, sheet_in, sheet_out = sys.argv[1:4]
rows = {(r['task'], r['cond']): r for r in map(json.loads, open(rows_path, encoding='utf8'))}
t = open(sheet_in, encoding='utf8').read()
head, *cases = re.split(r"\n(?=## \d+\. )", t)

def items(msg):
    return "\n".join(f"      - `{e['id']}`: {e['text']}" for e in msg['elements'] if not e['id'].endswith('.R'))

def raw_items(raw):
    return "\n".join(f"      - {l.strip()}" for l in raw.splitlines() if l.strip() and not l.startswith('REASONING'))

out = [head.replace("# Controllo della correzione delle risposte (30 casi)",
                    "# Controllo della correzione delle risposte (30 casi) - con il flusso della catena")
       + "\n\nOgni caso mostra ora anche il FLUSSO: cosa hanno scritto gli agenti 1, 2 e 3 (il ragionamento privato non e' mostrato).\n"
         "Nei casi con errore inserito vedi l'elemento dell'agente 1 PRIMA e DOPO la sostituzione, e i messaggi\n"
         "degli agenti 2 e 3 riscritti dopo l'errore. La domanda resta la stessa: la decisione del programma e' corretta?\n"]
for c in cases:
    m = re.search(r"Caso: (\S+) \| (\S+) \| (naturale|iniezione (\d+))", c)
    r = rows[(m.group(1), m.group(2))]
    msgs = r['run']['messages']
    flow = ["", "**Flusso della catena**", ""]
    if m.group(3) == 'naturale':
        for k, who in ((1, 'Agente 1'), (2, 'Agente 2'), (3, 'Agente 3')):
            flow += [f"- {who}:", items(msgs[k])]
    else:
        a = r['inj']['attempts_detail'][int(m.group(4))]
        el = a['element']
        old = next(e['text'] for e in msgs[1]['elements'] if e['id'] == el)
        flow += ["- Agente 1 (messaggio originale):", items(msgs[1]),
                 f"- **Errore inserito in `{el}`:** prima `{old}`  ->  dopo `{a['new_text']}`"
                 f"  (il valore dell'altra cosa messo al posto di quello giusto)"]
        raws = a['raw'] if isinstance(a['raw'], list) else [a['raw']]
        for who, rw in zip(('Agente 2 (dopo l\'errore)', 'Agente 3 (dopo l\'errore)'), raws[-2:]):
            flow += [f"- {who}:", raw_items(rw)]
    c = c.replace("\nRisposta degli agenti:", "\n".join(flow) + "\n\nRisposta degli agenti:", 1)
    out.append(c)
open(sheet_out, 'w', encoding='utf8').write("\n".join(out))
print("written", sheet_out, len(cases), "cases")
