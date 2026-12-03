"""Pre-registration 05 runner: HotpotQA comparison questions, 3 writing levels x declared sources.

For every (question, condition): ONE natural run of the three agents. If it is correct, the
injected track swaps one compared value in agent 1's message and reruns agents 2-3 (one run,
two judge cases: slip and confusion). If it is wrong, it is a natural error for the hybrid
origin labelling (label05.py). Results are appended one line per (question, condition), so a
stopped run resumes where it stopped.

  python run05.py --data data/hotpot_dev_distractor_v1.json --gold GOLD.jsonl --ids IDS.txt \
                  --llm mock                                     # code check, free
  python run05.py ... --llm openai --model Qwen/Qwen3.5-9B --config config_05a.json --out results_05a
"""
import argparse
import datetime
import hashlib
import json
import os
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from r2.fam05 import Comparison05
from r2.families import _norm
from r2.pipeline05 import inject05, item_words, judge_messages, run_chain05
from r2.prompts05 import LEVELS, prompts_hash05

CONDS = [(w, p) for w in LEVELS for p in (False, True)]


def cname(w, p):
    return w + ("+prov" if p else "")


def slim(run):
    return {"messages": run["messages"], "final": run["final"], "raw": run["raw"],
            "usage": run["usage"], "valid": run["valid"]}


def k_lookalike(messages, element, with_sources):
    """Look-alikes of `element` among agent 1-2 items: same normalised text and, when sources
    are shown, the same declared sources. Includes the element itself."""
    els = [e for m in messages[1:3] for e in m["elements"] if not e["id"].endswith(".R") and not e.get("final")]
    tgt = next((e for e in els if e["id"] == element), None)
    if tgt is None:
        return None
    sig = lambda e: (_norm(e["text"]), tuple(sorted(e.get("sources") or ())) if with_sources else ())
    return sum(sig(e) == sig(tgt) for e in els)


def run_one(task, w, p, llm, fam, cfg, rng, scorer):
    vis = cfg.get("visibility", "spec")
    clean = run_chain05(task, w, p, llm, fam, max_tokens=cfg["max_tokens"], visibility=vis)
    sc = fam.score(clean["final"], task, scorer)
    outcome = "no_final" if clean["final"] is None else ("correct" if sc["ok"] else "wrong")
    if outcome == "wrong" and sc.get("incomplete"):
        outcome = "incomplete"  # amendment 1: no verdict or a missing value: separate outcome
    if outcome == "wrong" and sc.get("uncertain"):
        outcome = "uncertain"  # only when no scorer model is given
    words = item_words(clean)
    row = {"task": task["id"], "cond": cname(w, p), "writing": w, "prov": p, "outcome": outcome, "score": sc,
           "words": words, "tokens_in": clean["usage"]["in"], "tokens_out": clean["usage"]["out"],
           "calls": clean["usage"]["calls"], "run": slim(clean), "inj": None}
    if outcome == "correct":
        rec, att = inject05(clean, task, w, p, llm, fam, rng, max_tokens=cfg["max_tokens"], visibility=vis,
                            scorer=scorer)
        for x in att:
            row["calls"] += x["run"]["usage"]["calls"]
            row["tokens_in"] += x["run"]["usage"]["in"]; row["tokens_out"] += x["run"]["usage"]["out"]
        info = {"attempts": len(att), "outcomes": [x["outcome"] for x in att], "decisive": rec is not None}
        if rec:
            info.update({k: rec[k] for k in ("entity", "element", "target", "value", "origin", "original_text",
                                             "new_text", "agent_sources", "slip_sources", "confusion_sources",
                                             "source_check", "indistinguishable", "score")})
            info["run"] = slim(rec["run"])
            if p:
                for kind, src in (("slip", rec["slip_sources"]), ("confusion", rec["confusion_sources"])):
                    info[f"k_{kind}"] = k_lookalike(judge_messages(rec["run"], rec["element"], src),
                                                    rec["element"], True)
            else:
                info["k"] = k_lookalike(judge_messages(rec["run"], rec["element"], []), rec["element"], False)
        row["inj"] = info
    return row


def run_all(tasks, llm, fam, cfg, out_path, budget=None, workers=1, scorer=None, log=print):
    done, rows = set(), []
    if out_path and os.path.exists(out_path):
        for l in open(out_path, encoding="utf8"):
            r = json.loads(l); rows.append(r); done.add((r["task"], r["cond"]))
    cost = lambda r: (r["tokens_in"] * budget["price_in_per_mtok"] + r["tokens_out"] * budget["price_out_per_mtok"]) / 1e6
    state = {"calls": sum(r["calls"] for r in rows), "cost": sum(cost(r) for r in rows) if budget else 0.0}
    jobs = [(t, w, p) for t in tasks for w, p in CONDS if (t["id"], cname(w, p)) not in done]
    lock, stop = threading.Lock(), threading.Event()

    def work(job):
        t, w, p = job
        if stop.is_set():
            return
        rng = random.Random(f'{cfg["seed"]}|{t["id"]}|{cname(w, p)}')
        row = run_one(t, w, p, llm, fam, cfg, rng, scorer)
        with lock:
            rows.append(row)
            state["calls"] += row["calls"]
            state["cost"] += cost(row) if budget else 0.0
            if out_path:
                with open(out_path, "a", encoding="utf8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if len(rows) % 30 == 0:
                log(f"{len(rows)}/{len(tasks) * len(CONDS)} done, calls {state['calls']}"
                    + (f", cost ~{state['cost']:.2f} USD" if budget else ""))
            if budget and (state["calls"] >= budget["max_calls"] or state["cost"] >= budget["max_cost_usd"]):
                if not stop.is_set():
                    stop.set(); log(f"STOP: budget reached (calls {state['calls']}, cost ~{state['cost']:.2f} USD)")

    if workers <= 1:
        for j in jobs:
            work(j)
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for f in as_completed([ex.submit(work, j) for j in jobs]):
                f.result()
    return rows


def pilot_report(rows, word_limit=8):
    """Feasibility numbers for the pilot criteria (no judge, no effect of sources)."""
    L = ["PER CONDITION (natural runs)",
         f"{'cond':14s}{'n':>5s}{'correct':>9s}{'wrong':>8s}{'nofinal':>9s}{'incompl':>8s}{'uncert':>8s}"
         f"{'words/it':>9s}{'<=8w':>7s}{'samek':>7s}{'m1empty':>8s}"]
    for w in LEVELS:
        for p in (False, True):
            rs = [r for r in rows if r["cond"] == cname(w, p)]
            if not rs:
                continue
            n = len(rs)
            frac = lambda o: sum(r["outcome"] == o for r in rs) / n
            unc = sum(bool(r["score"].get("uncertain")) for r in rs) / n
            ws = [x for r in rs for x in r["words"]]
            same = sum(_has_twin(r["run"]["messages"]) for r in rs) / n
            L.append(f"{cname(w, p):14s}{n:5d}{frac('correct'):9.3f}{frac('wrong'):8.3f}{frac('no_final'):9.3f}"
                     f"{frac('incomplete'):8.3f}"
                     f"{unc:8.3f}{(sum(ws) / len(ws) if ws else 0):9.1f}"
                     f"{(sum(x <= word_limit for x in ws) / len(ws) if ws else 0):7.3f}{same:7.3f}"
                     f"{sum(_m1_empty(r['run']['messages']) for r in rs) / n:8.3f}")
    L.append("\nINJECTED TRACK (on correct natural runs)")
    L.append(f"{'cond':14s}{'base':>6s}{'decisive':>10s}{'no_final':>10s}{'incompl':>9s}{'not_dec':>9s}{'no_target':>11s}"
             f"{'mean k':>8s}{'k slip':>8s}{'k conf':>8s}{'indist':>8s}{'srcbad':>8s}")
    for w in LEVELS:
        for p in (False, True):
            rs = [r for r in rows if r["cond"] == cname(w, p) and r["inj"] is not None]
            if not rs:
                continue
            n = len(rs)
            dec = [r["inj"] for r in rs if r["inj"]["decisive"]]
            outs = [o for r in rs for o in r["inj"]["outcomes"]]
            notarget = sum(r["inj"]["attempts"] == 0 for r in rs)
            def mk(key):
                v = [d[key] for d in dec if d.get(key) is not None]
                return sum(v) / len(v) if v else float("nan")
            L.append(f"{cname(w, p):14s}{n:6d}{len(dec) / n:10.3f}{outs.count('no_final') / max(1, len(outs)):10.3f}"
                     f"{outs.count('incomplete') / max(1, len(outs)):9.3f}"
                     f"{outs.count('not_decisive') / max(1, len(outs)):9.3f}{notarget / n:11.3f}"
                     f"{mk('k'):8.2f}{mk('k_slip'):8.2f}{mk('k_confusion'):8.2f}"
                     f"{sum(bool(d.get('indistinguishable')) for d in dec):8d}"
                     f"{sum(d.get('source_check') != 'ok' for d in dec):8d}")
    L.append("\nINCOMPLETE FINAL LINES, with vs without sources (criterion 9 and commitment 1)")
    for w in LEVELS:
        parts = []
        for p in (False, True):
            rs = [r for r in rows if r["cond"] == cname(w, p)]
            inj = [o for r in rs if r["inj"] for o in r["inj"]["outcomes"]]
            if rs:
                parts.append(f"{'with' if p else 'without'} sources: natural {sum(r['outcome'] == 'incomplete' for r in rs) / len(rs):.3f}"
                             f", injected reruns {inj.count('incomplete') / max(1, len(inj)):.3f}")
        if parts:
            L.append(f"  {w:7s} " + " | ".join(parts))
    tin = sum(r["tokens_in"] for r in rows); tout = sum(r["tokens_out"] for r in rows)
    L.append(f"\nCALLS {sum(r['calls'] for r in rows)} | TOKENS IN {tin} | TOKENS OUT {tout}")
    return "\n".join(L)


def _m1_empty(messages):
    """Agent 1 wrote no transmitted item (for example it ran out of tokens while reasoning)."""
    return not [e for e in messages[1]["elements"] if not e["id"].endswith(".R") and not e.get("final")]


def _has_twin(messages):
    """True if agent 1 wrote two items with the same normalised text."""
    t = [_norm(e["text"]) for e in messages[1]["elements"] if not e["id"].endswith(".R") and not e.get("final")]
    return len(t) != len(set(t))


def load_tasks(path, ids):
    rows = {r["_id"]: r for r in json.load(open(path, encoding="utf8"))}
    return [{"id": i, "question": rows[i]["question"], "answer": rows[i]["answer"], "type": rows[i]["type"],
             "context": [(t, s) for t, s in rows[i]["context"]],
             "supporting_facts": rows[i]["supporting_facts"]} for i in ids]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--llm", choices=["mock", "openai"], default="mock")
    ap.add_argument("--model", default="mock")
    ap.add_argument("--config", default="config_05a.json")
    ap.add_argument("--out", default="results_05")
    ap.add_argument("--workers", type=int, default=None)
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    gold = Comparison05.load_gold(a.gold)
    fam = Comparison05(gold)
    ids = [l.strip() for l in open(a.ids) if l.strip()]
    bad = [i for i in ids if i not in gold or gold[i].get("checks")]
    if bad:
        print(f"{len(bad)} questions skipped: gold values missing or failing the checks (listed in skipped_gold.txt)")
    ids = [i for i in ids if i not in bad]
    if cfg.get("n_questions") and len(ids) > cfg["n_questions"]:
        ids = ids[:cfg["n_questions"]]  # amendment 1: the first n eligible questions, in file order
    tasks = load_tasks(a.data, ids)
    cfg_hash = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:16]
    print(f"questions {len(tasks)} | model {a.llm}:{a.model} | prompts {prompts_hash05(fam)} | config {cfg_hash}")
    if a.llm == "mock":
        from r2.llm05 import MockComparison
        from r2.fam05 import MockScorer
        llm, budget, scorer = MockComparison(fam, tasks, seed=7), None, MockScorer()
    else:
        from r2.llm import RealLLM
        b = cfg["budget"]
        if not (b["max_cost_usd"] > 0 and b["price_in_per_mtok"] > 0):
            raise SystemExit("Fill prices and max_cost_usd in the config first.")
        llm, budget = RealLLM(a.llm, a.model, temperature=cfg["temperature"], extra_body=cfg.get("extra_body")), b
        from r2.fam05 import Scorer
        scorer = Scorer(RealLLM(a.llm, cfg["scorer_model"], temperature=0.0))
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "skipped_gold.txt"), "w").write("\n".join(bad))
    tag = f"cmp_{a.model}".replace("/", "-")
    out_path = os.path.join(a.out, f"{tag}.jsonl")
    json.dump({"date": datetime.date.today().isoformat(), "model": a.model, "n": len(tasks),
               "prompts_hash": prompts_hash05(fam), "config_hash": cfg_hash, "config": cfg},
              open(os.path.join(a.out, f"{tag}_info.json"), "w"), indent=2)
    workers = a.workers or (1 if a.llm == "mock" else cfg.get("workers", 8))
    rows = run_all(tasks, llm, fam, cfg, out_path, budget, workers, scorer)
    if scorer is not None and scorer.log:
        with open(os.path.join(a.out, f"{tag}_scorer_log.jsonl"), "a", encoding="utf8") as f:
            for x in scorer.log:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
    txt = pilot_report(rows)
    print(txt)
    open(os.path.join(a.out, f"{tag}_report.txt"), "w").write(txt)


if __name__ == "__main__":
    main()
