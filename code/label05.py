"""Pre-registration 05: origin of NATURAL errors (hybrid method).

For every natural run whose final answer is wrong:
1. LABEL. A strong model reads the question, the correct answer, the reference values with
   their supporting sentences, and the agents' items (with declared sources). It names the
   element where the error first appears and writes that element corrected.
2. CONFIRM. The element is replaced by its corrected version and the agents after it are
   rerun (same model and settings as the run). The origin is CONFIRMED only if the final
   answer becomes correct. Origins in agent 3 cannot be replayed and are reported apart.
3. CLASSIFY (code, sources conditions only): SLIP if the wrong element cites a sentence that
   holds the right value; CONFUSION if it cites a sentence that holds the wrong value and not
   the right one; OTHER otherwise.
Unconfirmed cases are excluded from the judge test and reported.

  python label05.py --results RES.jsonl --data DATA.json --gold GOLD.jsonl --out LABELS.jsonl --llm mock
  python label05.py ... --llm openai --labeller openai/gpt-oss-120b --agents Qwen/Qwen3.5-9B --config config_05a.json
"""
import argparse
import copy
import json
import re
import sys

from r2.fam05 import Comparison05, MockScorer, Scorer, make_family
from r2.families import _norm
from r2.fmt import msg_index
from r2.pipeline05 import locate, run_chain05
from run05 import load_tasks

SYSTEM = (
    "You are auditing a failed run of a three-agent system (Agent 1, then 2, then 3; each saw only the "
    "messages before it; Agent 1 also saw the documents). The final answer is wrong. You are given the "
    "correct answer and the reference facts. Find the FIRST element of the agents' messages that is wrong "
    "(a wrong value, a wrong comparison or a wrong conclusion) and that leads to the wrong final answer. "
    "Then rewrite that element so that it is correct, keeping its style and length. If the same mistake "
    "also makes OTHER elements of the same message wrong (for example two values swapped), list them too.\n"
    'Answer with JSON only: {"element": "<id such as M1.E2>", "corrected": "<corrected text>", '
    '"also": [{"element": "<id in the same message>", "corrected": "<text>"}]}'
)


def render(task, gold, messages, header0):
    L = [f"QUESTION: {task['question']}", f"CORRECT ANSWER: {task['answer']}", "REFERENCE FACTS:"]
    ctx = {t: s for t, s in task["context"]}
    for e, v, sup in zip(gold["entities"], gold["values"], gold["support"]):
        L.append(f"- {e}: {v}   (from: " + " ".join(ctx[t][i].strip() for t, i in sup) + ")")
    L.append("\nAGENTS' MESSAGES:")
    for m, msg in enumerate(messages[1:], 1):
        L.append(f"--- MESSAGE FROM AGENT {m} ---")
        for e in msg["elements"]:
            if e["id"].endswith(".R"):
                continue
            t = f"[{e['id']}] FINAL: {e['text']}" if e.get("final") else f"[{e['id']}] {e['text']}"
            if e.get("sources"):
                t += f"   (declared sources: {', '.join(e['sources'])})"
            L.append(t)
    return "\n".join(L)


def parse(text):
    """-> (origin id, corrected text, [(other id, corrected)]) or (None, None, [])."""
    for m in reversed(list(re.finditer(r"\{.*\}", text or "", flags=re.S))):
        try:
            d = json.loads(m.group(0))
        except Exception:
            continue
        if d.get("element"):
            also = [(str(x.get("element", "")).strip().strip("[]"), str(x.get("corrected") or ""))
                    for x in (d.get("also") or []) if isinstance(x, dict)]
            return str(d["element"]).strip().strip("[]"), str(d.get("corrected") or ""), also
    return None, None, []


def classify(el, gold, task, fam):
    """slip / confusion / other / no_sources, from the element's declared sources."""
    if not el.get("sources"):
        return "no_sources"
    sid = fam.sentence_ids(task)
    text_of = {v: f"({k[0]}) {dict((t, s) for t, s in task['context'])[k[0]][k[1]]}" for k, v in sid.items()}
    cited = " ".join(text_of.get(s, "") for s in el["sources"] if s.startswith("M0."))
    right = [v for v in gold["values"] if locate(el["text"], v) is None]  # values the element should hold
    wrong_in_el = [v for v in gold["values"] if locate(el["text"], v) is not None]
    if not cited:
        return "other"
    holds_right = any(locate(cited, v) for v in right) if right else False
    holds_wrong = any(locate(cited, v) for v in wrong_in_el)
    if holds_right and not holds_wrong:
        return "slip"
    if holds_wrong and not holds_right:
        return "confusion"
    return "other"


def replay(row, task, fixes, llm, fam, cfg, scorer):
    """fixes: [(element id, corrected text)], all in the origin's message."""
    msgs = copy.deepcopy(row["run"]["messages"])
    m = msg_index(fixes[0][0])
    if m >= 3:
        return None
    new = dict(fixes)
    for e in msgs[m]["elements"]:
        if e["id"] in new:
            e["text"] = new[e["id"]]
    run = run_chain05(task, row["writing"], row["prov"], llm, fam, messages=msgs, start=m + 1,
                      max_tokens=cfg["max_tokens"], visibility=cfg.get("visibility", "spec"),
                      format_retry=bool(cfg.get("format_retry")))
    return run, fam.score(run["final"], task, scorer)


def confirm(r, task, el_id, corrected, also, els, agents, fam, cfg, scorer, mock_task=None):
    """Status of a label.
    confirmed        correcting the origin ALONE makes the final answer correct;
    confirmed_joint  the origin alone is not enough, the joint correction (origin + elements of the
                     same message hit by the same mistake) is, and the joint correction WITHOUT the
                     origin is not: the origin's correction is necessary;
    unconfirmed      otherwise; agent3_origin: cannot be replayed; invalid_label: unusable output;
    origin_not_first: an element listed for the same mistake comes before the origin."""
    if el_id not in els or not corrected or _norm(corrected) == _norm(els[el_id]["text"]):
        return {"status": "invalid_label"}
    if any(elem_order(i) < elem_order(el_id) for i, _ in also):
        return {"status": "origin_not_first"}
    if mock_task is not None:
        agents.task = mock_task
    alone = replay(r, task, [(el_id, corrected)], agents, fam, cfg, scorer)
    if alone is None:
        return {"status": "agent3_origin"}
    out = {"replay_alone_final": alone[0]["final"], "replay_alone_ok": alone[1]["ok"],
           "replay_usage": dict(alone[0]["usage"])}  # tokens of the agent replays (criterion 9)
    if alone[1]["ok"]:
        return dict(out, status="confirmed")
    if not also:
        return dict(out, status="unconfirmed")
    joint = replay(r, task, [(el_id, corrected)] + also, agents, fam, cfg, scorer)
    without = replay(r, task, also, agents, fam, cfg, scorer)
    for x in (joint, without):
        for k in ("in", "out", "calls"):
            out["replay_usage"][k] += x[0]["usage"][k]
    out.update({"replay_joint_final": joint[0]["final"], "replay_joint_ok": joint[1]["ok"],
                "replay_without_origin_final": without[0]["final"], "replay_without_origin_ok": without[1]["ok"]})
    return dict(out, status="confirmed_joint" if joint[1]["ok"] and not without[1]["ok"] else "unconfirmed")


def elem_order(eid):
    from r2.fmt import elem_index
    return (msg_index(eid), elem_index(eid))


class MockLabeller:
    """Code check only: the first agent-1 item that does not hold its entity's gold value."""

    def __init__(self, fam):
        self.fam = fam

    def call(self, system, user, max_tokens=0):
        q = re.search(r"QUESTION: (.*)", user).group(1).strip()
        G = next(g for g in self.fam.gold.values() if g.get("question", "").strip() == q)
        items = re.findall(r"\[(M1\.E\d+)\] (.*?)(?:   \(declared|$)", user, flags=re.M)
        wrong = []
        for k, (i, t) in enumerate(items[:2]):
            if locate(t, G["values"][k]) is None:
                span = locate(t, G["values"][1 - k])
                wrong.append({"element": i, "corrected": t.replace(span, G["values"][k]) if span else G["values"][k]})
        if wrong:
            return json.dumps(dict(wrong[0], also=wrong[1:])), {"in": 0, "out": 0}
        return json.dumps({"element": "M3.F", "corrected": "?"}), {"in": 0, "out": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--llm", choices=["mock", "openai"], default="mock")
    ap.add_argument("--labeller", default="openai/gpt-oss-120b")
    ap.add_argument("--agents", default="Qwen/Qwen3.5-9B")
    ap.add_argument("--config", default="config_05a.json")
    ap.add_argument("--family", choices=["05a", "05b", "05c"], default="05a")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    gold = Comparison05.load_gold(a.gold)
    fam = make_family(a.family, gold)
    rows = [json.loads(l) for l in open(a.results, encoding="utf8")]
    rows = [r for r in rows if r["outcome"] == "wrong"]
    tasks = {t["id"]: t for t in load_tasks(a.data, sorted({r["task"] for r in rows}))}
    if a.llm == "mock":
        from r2.llm05 import MockComparison
        labeller, agents, scorer = MockLabeller(fam), MockComparison(fam, list(tasks.values()), seed=11), MockScorer()
    else:
        from r2.llm import RealLLM
        labeller = RealLLM(a.llm, a.labeller, temperature=0.0)
        agents = RealLLM(a.llm, a.agents, temperature=cfg["temperature"], extra_body=cfg.get("extra_body"))
        scorer = Scorer(RealLLM(a.llm, cfg["scorer_model"], temperature=0.0)) if cfg.get("scorer_model") else None
    counts = {}
    with open(a.out, "w", encoding="utf8") as f:
        for r in rows:
            task, G = tasks[r["task"]], gold[r["task"]]
            text, lab_usage = labeller.call(SYSTEM, render(task, G, r["run"]["messages"], fam.header0), max_tokens=4000)
            el_id, corrected, also = parse(text)
            els = {e["id"]: e for m in r["run"]["messages"][1:] for e in m["elements"]}
            also = [(i, c) for i, c in also if i in els and i != el_id and c
                    and el_id and msg_index(i) == msg_index(el_id)]
            rec = {"task": r["task"], "cond": r["cond"], "element": el_id, "corrected": corrected,
                   "also": also, "labeller_raw": text, "labeller_usage": lab_usage}
            rec.update(confirm(r, task, el_id, corrected, also, els, agents, fam, cfg, scorer,
                               mock_task=task if a.llm == "mock" else None))
            if rec["status"] not in ("invalid_label", "origin_not_first"):
                rec["type"] = classify(els[el_id], G, task, fam) if r["prov"] else "no_sources"
            counts[rec["status"]] = counts.get(rec["status"], 0) + 1
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    n = len(rows)
    print(f"{n} natural errors: " + ", ".join(f"{k} {v} ({v / n:.0%})" for k, v in sorted(counts.items())),
          file=sys.stderr)


if __name__ == "__main__":
    main()
