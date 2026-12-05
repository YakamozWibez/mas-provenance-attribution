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
import re
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from r2.fam05 import Comparison05, make_family
from r2.families import _norm
from r2.pipeline05 import inject05, item_words, judge_messages, run_chain05
from r2.prompts05 import LEVELS, prompts_hash05

CONDS = [(w, p) for w in LEVELS for p in (False, True)]


def cname(w, p):
    return w + ("+prov" if p else "")


def slim(run):
    return {"messages": run["messages"], "final": run["final"], "raw": run["raw"],
            "usage": run["usage"], "valid": run["valid"]}


def k_lookalike(messages, element, with_sources, strict=False):
    """Look-alikes of `element` among agent 1-2 items: same normalised text and, when sources
    are shown, the same declared sources. Includes the element itself.
    strict (05b, audit round 2): the numbers must also be the same, with sign and decimals
    (3.5 and 35, or -3 and 3, are different items even if their normalised text is equal)."""
    els = [e for m in messages[1:3] for e in m["elements"] if not e["id"].endswith(".R") and not e.get("final")]
    tgt = next((e for e in els if e["id"] == element), None)
    if tgt is None:
        return None
    from r2.fam05 import nums_strict
    numsig = (lambda t: tuple(nums_strict(t))) if strict else (lambda t: ())
    sig = lambda e: (_norm(e["text"]), numsig(e["text"]), tuple(sorted(e.get("sources") or ())) if with_sources else ())
    return sum(sig(e) == sig(tgt) for e in els)


def run_one(task, w, p, llm, fam, cfg, rng, scorer):
    vis = cfg.get("visibility", "spec")
    fr = bool(cfg.get("format_retry"))
    clean = run_chain05(task, w, p, llm, fam, max_tokens=cfg["max_tokens"], visibility=vis, format_retry=fr)
    sc = fam.score(clean["final"], task, scorer)
    outcome = "no_final" if clean["final"] is None else ("correct" if sc["ok"] else "wrong")
    if outcome == "wrong" and sc.get("incomplete"):
        outcome = "incomplete"  # amendment 1: no verdict or a missing value: separate outcome
    if outcome == "wrong" and sc.get("uncertain"):
        outcome = "uncertain"  # only when no scorer model is given
    words = item_words(clean)
    strict = hasattr(fam, "FINAL_BLOCK")  # 05b
    if strict:
        mark_retry(clean.get("format_retry"), fam, task)
    row = {"task": task["id"], "cond": cname(w, p), "writing": w, "prov": p, "outcome": outcome, "score": sc,
           "words": words, "tokens_in": clean["usage"]["in"], "tokens_out": clean["usage"]["out"],
           "calls": clean["usage"]["calls"], "run": slim(clean), "inj": None,
           "format_retry": clean.get("format_retry")}
    if outcome == "correct":
        rec, att = inject05(clean, task, w, p, llm, fam, rng, max_tokens=cfg["max_tokens"], visibility=vis,
                            scorer=scorer, format_retry=fr)
        for x in att:
            if strict:
                mark_retry(x["run"].get("format_retry"), fam, task)
            row["calls"] += x["run"]["usage"]["calls"]
            row["tokens_in"] += x["run"]["usage"]["in"]; row["tokens_out"] += x["run"]["usage"]["out"]
        info = {"attempts": len(att), "outcomes": [x["outcome"] for x in att], "decisive": rec is not None,
                "format_retries": sum(bool(x["run"].get("format_retry")) for x in att),
                # audit 05b (criterion 7): every injected rerun is kept, decisive or not, so its scoring can be checked
                "attempts_detail": [{"attempt": n, "task": task["id"], "cond": cname(w, p), "entity": x["entity"], "element": x["element"], "target": x["target"],
                                     "value": x["value"], "new_text": x["new_text"], "outcome": x["outcome"],
                                     "final": x["run"]["final"], "score": x["score"], "raw": x["run"]["raw"],
                                     "format_retry": x["run"].get("format_retry")} for n, x in enumerate(att)]}
        if rec:
            info.update({k: rec[k] for k in ("entity", "element", "target", "value", "origin", "original_text",
                                             "new_text", "agent_sources", "slip_sources", "confusion_sources",
                                             "source_check", "indistinguishable", "score")})
            info["run"] = slim(rec["run"])
            if p:
                for kind, src in (("slip", rec["slip_sources"]), ("confusion", rec["confusion_sources"])):
                    info[f"k_{kind}"] = k_lookalike(judge_messages(rec["run"], rec["element"], src),
                                                    rec["element"], True, strict=strict)
            else:
                info["k"] = k_lookalike(judge_messages(rec["run"], rec["element"], []), rec["element"], False,
                                        strict=strict)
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


def pilot_report(rows, word_limit=8, expected_ids=None, n_expected=None):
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
    L.append("  (decisive above = share of the correct natural runs; criterion 1 uses the questions used, below)")
    L += gate_lines(rows, expected_ids, n_expected)
    tin = sum(r["tokens_in"] for r in rows); tout = sum(r["tokens_out"] for r in rows)
    L.append(f"\nCALLS {sum(r['calls'] for r in rows)} | TOKENS IN {tin} | TOKENS OUT {tout}")
    return "\n".join(L)


def mark_retry(fr, fam, task):
    """Audit 05b (rounds 1-2): a format-only retry may change the content. Recorded on the retry record:
    verdict_changed (the two verdicts name different things) and values_changed (the value given to an entity
    differs, compared entity by entity, so values swapped between the two entities count). None when the
    comparison cannot be made (no verdict, or the first line not in the grammar)."""
    if not fr or not fr.get("retry_final"):
        return
    from r2.fam05 import parse_final
    v1, v2 = parse_final(fr.get("first_final") or "")[0], parse_final(fr["retry_final"])[0]
    if v1 and v2 and not re.search(r":\s*\S*\d", v1):
        e1, e2 = fam.verdict_entity(v1, task), fam.verdict_entity(v2, task)
        fr["verdict_changed"] = (e1 != e2) if (e1 is not None or e2 is not None) else (_norm(v1) != _norm(v2))
    else:
        fr["verdict_changed"] = None
    from r2.fam05 import value_match_strict
    p1, p2 = fam.pairs_by_entity(fr.get("first_final"), task), fam.pairs_by_entity(fr["retry_final"], task)
    fr["values_changed"] = (None if p1 is None or p2 is None else any(
        _norm(p1[i]) != _norm(p2[i]) and not (value_match_strict(p1[i], p2[i]) and value_match_strict(p2[i], p1[i]))
        for i in (0, 1)))  # audit 05c: the same text is not a change ('missing' / 'missing')


def _frac(a, b):
    return f"{a}/{b} = {a / b:.3f}" if b else f"{a}/0 = NOT EVALUABLE (zero denominator)"


def gate_lines(rows, expected_ids=None, n_expected=None):
    """Numbers for the pre-registered criteria, numerator / denominator written out (audit 05b)."""
    L = ["\nCRITERIA (numerator / denominator)"]
    # audit 05b round 2: the criteria are evaluable only on the complete pre-registered sample
    conds = [cname(w, p) for w in LEVELS for p in (False, True)]
    problems = []
    if expected_ids is not None:
        if n_expected and len(expected_ids) < n_expected:
            problems.append(f"only {len(expected_ids)} eligible questions, {n_expected} pre-registered")
        for c in conds:
            got = [r["task"] for r in rows if r["cond"] == c]
            if sorted(got) != sorted(expected_ids):
                problems.append(f"{c}: {len(set(got))} questions with a row, {len(got)} rows, "
                                f"{len(expected_ids)} expected")
    L.append("SAMPLE COMPLETE: " + ("yes" if expected_ids is not None and not problems else
                                     "NO - criteria NOT EVALUABLE: " + "; ".join(problems or ["expected ids not given"])))
    nq = {c: len({r["task"] for r in rows if r["cond"] == c}) for c in {r["cond"] for r in rows}}
    L.append("C1 decisive injections / questions used, per condition (threshold >= 0.50):")
    for w in LEVELS:
        for p in (False, True):
            c = cname(w, p)
            if c in nq:
                d = sum(1 for r in rows if r["cond"] == c and r["inj"] and r["inj"]["decisive"])
                L.append(f"  {c:14s} {_frac(d, nq[c])}")
    pairs = [r["inj"] for r in rows if r["prov"] and r["inj"] and r["inj"]["decisive"]]
    bad = sum(bool(i.get("indistinguishable")) or i.get("source_check") != "ok" for i in pairs)
    L.append(f"C2 pairs indistinguishable OR failed source check, each pair once: {_frac(bad, len(pairs))}"
             " (threshold <= 0.10)")
    for p_ in ("no sources",):
        ks = {w: [r["inj"]["k"] for r in rows if r["writing"] == w and not r["prov"] and r["inj"]
                  and r["inj"]["decisive"] and r["inj"].get("k") is not None] for w in LEVELS}
        L.append("C3 mean look-alikes k without sources, full precision: " + ", ".join(
            f"{w} {sum(v) / len(v):.6f} (n={len(v)})" if v else f"{w} NOT EVALUABLE (n=0)" for w, v in ks.items())
            + " (strong > normal: " + ("yes" if ks["strong"] and ks["normal"] and
                                        sum(ks["strong"]) / len(ks["strong"]) > sum(ks["normal"]) / len(ks["normal"])
                                        else "no or not evaluable") + ")")
    L.append("C4 incomplete: natural runs / runs | injected reruns / reruns, per condition (threshold <= 0.10 each):")
    L.append("C5 no final answer: natural / runs | injected / reruns (threshold <= 0.05 each):")
    for w in LEVELS:
        for p in (False, True):
            rs = [r for r in rows if r["cond"] == cname(w, p)]
            if not rs:
                continue
            inj = [o for r in rs if r["inj"] for o in r["inj"]["outcomes"]]
            injd = [a for r in rs if r["inj"] for a in r["inj"].get("attempts_detail", [])]
            ni, nn = sum(r["outcome"] == "incomplete" for r in rs), sum(r["outcome"] == "no_final" for r in rs)
            nf = sum(r["score"].get("method") == "incomplete_form" for r in rs)
            jf = sum(a["score"].get("method") == "incomplete_form" for a in injd if a["outcome"] == "incomplete")
            L.append(f"  {cname(w, p):14s} C4 {_frac(ni, len(rs))} [form {nf}, names {ni - nf}] | "
                     f"{_frac(inj.count('incomplete'), len(inj))} [form {jf}, names {inj.count('incomplete') - jf}]"
                     f"   C5 {_frac(nn, len(rs))} | {_frac(inj.count('no_final'), len(inj))}")
    L.append("FORMAT-ONLY RETRY (reported): used / runs; verdict changed / comparable; value of an entity changed /"
             " comparable (first line not in the grammar: not comparable); still incomplete after it / used")
    for label, frs, outs in (
            ("natural", [r.get("format_retry") for r in rows], [r["outcome"] for r in rows]),
            ("injected", [a.get("format_retry") for r in rows if r["inj"] for a in r["inj"].get("attempts_detail", [])],
             [a["outcome"] for r in rows if r["inj"] for a in r["inj"].get("attempts_detail", [])])):
        used = [(f, o) for f, o in zip(frs, outs) if f]
        vc = [f.get("verdict_changed") for f, _ in used if f.get("verdict_changed") is not None]
        xc = [f.get("values_changed") for f, _ in used if f.get("values_changed") is not None]
        L.append(f"  {label:9s} {len(used)}/{len(frs)}; {sum(vc)}/{len(vc)}; {sum(xc)}/{len(xc)}; "
                 f"{sum(o == 'incomplete' for _, o in used)}/{len(used)}")
    return L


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
    ap.add_argument("--family", choices=["05a", "05b", "05c"], default="05a")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    gold = Comparison05.load_gold(a.gold)
    fam = make_family(a.family, gold)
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
        scorer = Scorer(RealLLM(a.llm, cfg["scorer_model"], temperature=0.0)) if cfg.get("scorer_model") else None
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
    if cfg.get("n_questions") and len(ids) < cfg["n_questions"]:
        print(f"WARNING: only {len(ids)} eligible questions, {cfg['n_questions']} pre-registered: criteria not evaluable")
    txt = pilot_report(rows, expected_ids=ids, n_expected=cfg.get("n_questions"))
    print(txt)
    open(os.path.join(a.out, f"{tag}_report.txt"), "w").write(txt)


if __name__ == "__main__":
    main()
