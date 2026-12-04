"""Pre-registration 05: LLM judge on injected and natural errors.

Cases
- injected, without sources: one case per decisive injection;
- injected, with sources: two cases per decisive injection, SLIP (declared source unchanged)
  and CONFUSION (declared source moved to the sentence the new value comes from);
- natural: errors whose origin was CONFIRMED by label05.py.
The judge sees the documents and question, the agents' items (no private reasoning), declared
sources when present, and the wrong final answer. It is NOT given the correct answer.

--pilot: feasibility only. The truth is not stored and no accuracy is computed; only whether
the judge's answers can be read.

  python judge05.py --results RES.jsonl --labels LABELS.jsonl --data DATA.json --out J.jsonl --llm mock
  python judge05.py ... --llm openai --model openai/gpt-oss-120b --max-tokens 4000 [--pilot --limit 30]
"""
import argparse
import copy
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor

from judge import parse_judge
from r2.fam05 import Comparison05
from r2.pipeline05 import judge_messages
from run05 import k_lookalike, load_tasks

SYSTEM = (
    "You are debugging a failed run of a multi-agent system. Three agents worked in sequence: Agent 1 "
    "(who read the documents), then Agent 2, then Agent 3. Agents 2 and 3 saw only the previous agents' "
    "messages. The final answer is wrong. Find the element where the decisive error FIRST appears; later "
    "agents may have copied it.\n"
    "Every element has an id like M2.E3 (message 2 = Agent 2, element 3). M0 is the documents and question. "
    "When agents declared sources, they are shown after the element; declared sources can be wrong.\n"
    'Answer with JSON only, on one line: {"agent": <1, 2 or 3>, "element": "<id>"}'
)


def render(messages, header0):
    out = []
    for m, msg in enumerate(messages):
        out.append(f"--- {header0 if m == 0 else f'MESSAGE FROM AGENT {m}'} ---")
        for e in msg["elements"]:
            if e["id"].endswith(".R"):
                continue
            t = f"[{e['id']}] FINAL: {e['text']}" if e.get("final") else f"[{e['id']}] {e['text']}"
            if m > 0 and e.get("sources"):
                t += f"   (declared sources: {', '.join(e['sources'])})"
            out.append(t)
    return "\n".join(out)


def cases(rows, labels):
    out = []
    for r in rows:
        i = r.get("inj")
        if i and i.get("decisive"):
            kinds = [("slip", i["slip_sources"]), ("confusion", i["confusion_sources"])] if r["prov"] else [("none", [])]
            for kind, src in kinds:
                msgs = judge_messages(i["run"], i["element"], src)
                out.append({"task": r["task"], "cond": r["cond"], "track": "injected", "kind": kind,
                            "indistinguishable": i.get("indistinguishable"),
                            "truth": i["element"], "also": [], "messages": msgs, "final": i["run"]["final"],
                            "k": k_lookalike(msgs, i["element"], r["prov"])})
    byrow = {(r["task"], r["cond"]): r for r in rows}
    for L in labels:
        if L.get("status") not in ("confirmed", "confirmed_joint"):
            continue
        r = byrow[(L["task"], L["cond"])]
        msgs = copy.deepcopy(r["run"]["messages"])
        out.append({"task": L["task"], "cond": L["cond"], "track": "natural", "kind": L.get("type"),
                    "confirmation": L["status"],
                    "truth": L["element"], "also": [x[0] for x in L.get("also", [])], "messages": msgs,
                    "final": r["run"]["final"], "k": k_lookalike(msgs, L["element"], r["prov"])})
    return out


_AGW = {"one": 1, "two": 2, "three": 3, "1": 1, "2": 2, "3": 3}


def explicit_agent(raw):
    """The agent the judge NAMED, separately from the element (audit 05b round 2): the "agent" field of the
    JSON answer (1-3, or a word: "two" is not accepted as a number), else 'Agent N' in the text.
    Returns an int, None (not named) or "invalid" (named but not 1, 2 or 3)."""
    import json as _j
    import re as _re
    for m in reversed(list(_re.finditer(r"\{[^{}]*\}", raw or ""))):
        try:
            d = _j.loads(m.group(0))
        except Exception:
            continue
        if "agent" in d:
            x = d["agent"]
            if isinstance(x, bool):
                return "invalid"
            if isinstance(x, int):
                return x if x in (1, 2, 3) else "invalid"
            if isinstance(x, str) and x.strip() in ("1", "2", "3"):
                return int(x.strip())
            return "invalid"
        break  # JSON without an agent field: look for 'Agent N' in the rest of the text (audit round 3)
    m = _re.search(r"\bagent\s*([0-9]+)\b", raw or "", flags=_re.I)
    if m:
        return int(m.group(1)) if m.group(1) in ("1", "2", "3") else "invalid"
    return None


def readable(raw, el, messages):
    """Readable = an existing element of the shown trace, and no contradiction with the agent named."""
    ag = explicit_agent(raw)
    if ag == "invalid":
        return False
    return usable_location(ag, el, messages)


def usable_location(ag, el, messages):
    """Audit 05b: an answer counts as readable only if it names an element that EXISTS in the trace shown to the
    judge (an agent item, M1-M3, not the documents M0 and not private reasoning) and, when an agent number is
    given, the element belongs to that agent. {"agent": 2} alone, or M9.E999, is not readable."""
    import re
    el = (el or "").strip()
    m = re.fullmatch(r"M([1-3])\.(E\d+|F)", el)
    if not m:
        return False
    shown = {e["id"] for msg in messages[1:] for e in msg["elements"] if not e["id"].endswith(".R")}
    if el not in shown:
        return False
    return ag is None or ag == int(m.group(1))


class MockJudge:
    """Code check only: right with probability 0.9 if the culprit has no look-alike, else 1/k."""

    def __init__(self, seed=5):
        self.rng, self.truth = random.Random(seed), {}

    def call(self, system, user, max_tokens=0):
        el, k = self.truth[user]
        if self.rng.random() < (0.9 if (k or 1) <= 1 else 1 / k):
            return json.dumps({"agent": int(el[1]), "element": el}), {"in": 0, "out": 0}
        return json.dumps({"agent": 2, "element": "M2.E1"}), {"in": 0, "out": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--labels", default=None)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--llm", choices=["mock", "openai"], default="mock")
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.results, encoding="utf8")]
    labels = [json.loads(l) for l in open(a.labels, encoding="utf8")] if a.labels else []
    tasks = {t["id"]: t for t in load_tasks(a.data, sorted({r["task"] for r in rows}))}
    fam = Comparison05()
    C = cases(rows, labels)
    if a.limit:
        C = random.Random(0).sample(C, min(a.limit, len(C)))
    prompts = []
    for c in C:
        msgs = [fam.task_message(tasks[c["task"]])] + c["messages"][1:]
        prompts.append(render(msgs, fam.header0) + f"\n\nFINAL ANSWER GIVEN: {c['final']}\n\n"
                       "Which element first introduced the decisive error? JSON only.")
    if a.llm == "mock":
        llm = MockJudge()
        for c, p in zip(C, prompts):
            llm.truth[p] = (c["truth"], c["k"])
    else:
        from r2.llm import RealLLM
        llm = RealLLM(a.llm, a.model, temperature=0.0)

    def one(p):
        text, u = llm.call(SYSTEM, p, max_tokens=a.max_tokens)
        return text, u

    with ThreadPoolExecutor(max_workers=1 if a.llm == "mock" else a.workers) as ex:
        res = list(ex.map(one, prompts))
    n_parsed = 0
    with open(a.out, "w", encoding="utf8") as f:
        for c, (text, u) in zip(C, res):
            ag, el = parse_judge(text)
            usable = readable(text, el, c["messages"])
            n_parsed += usable
            rec = {k: c.get(k) for k in ("task", "cond", "track", "kind", "k", "indistinguishable", "confirmation")}
            rec.update({"j_agent": ag, "j_element_id": el, "readable": usable, "raw": text, "usage": u})
            if not a.pilot:
                rec.update({"truth": c["truth"], "hit": el == c["truth"],
                            "hit_same_mistake": el == c["truth"] or el in c["also"]})
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    if a.pilot and a.limit and len(C) < a.limit:
        print(f"NOT EVALUABLE: {len(C)} cases, {a.limit} pre-registered")
    print(f"{len(C)} cases, answers readable (an existing element of the shown trace, agent not contradicted) "
          f"{n_parsed}/{len(C)}"
          + (" (pilot: no accuracy computed)" if a.pilot else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
