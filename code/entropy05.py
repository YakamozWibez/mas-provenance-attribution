"""EXPLORATORY (not pre-registered): does agent 3's uncertainty predict whether its correction is right?

When agent 3 overrides an injected value, its answer is sometimes the true value (restored) and sometimes an
invented one (confabulated). Plan, fixed before any sample is drawn (docs/exploratory_entropy_plan.md):
  1. Cases: all injected reruns of pilots 05b and 05c in which agent 3 overrode the injected value (restored or
     invented), plus an equal-size random sample of reruns in which it propagated it (selection_entropy.json).
  2. For each case, agent 3 alone is re-run n times at temperature T on the SAME input it received (agents 1-2
     unchanged, injected item included), with its pilot's prompts (05b or 05c).
  3. Each sample is labelled by (verdict entity or none, canonical value written for the injected entity).
     Semantic entropy  H = - sum_c p_c log2 p_c  over these labels.
  4. Main comparison: H for restored vs invented overrides (difference of means with bootstrap 95% CI, and the
     AUROC of low H as a predictor of 'restored'). Secondary: H for propagated cases; whether the majority answer
     over the samples restores the true value more often than the original (temperature 0) answer.
Usage (on the Mac, in r2_pipeline_v6):
  python3 entropy05.py run --pilot 05b --results results_05b --family 05b --config config_05b.json --out entropy/05b.jsonl
  python3 entropy05.py run --pilot 05c --results results_05c --family 05c --config config_05c.json --out entropy/05c.jsonl
  python3 entropy05.py analyze --files entropy/05b.jsonl entropy/05c.jsonl
"""
import argparse, collections, copy, json, math, os, random, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from r2.fam05 import Comparison05b, make_family, full_date_strict, nums_strict, value_match_strict, _n
from r2.fmt import parse_output
from r2.pipeline05 import merge_final_lines, run_chain05


def label(fam, final, task, i):
    if not final:
        return ("no_final",)
    ve = fam.verdict_entity(final.split(";")[0], task) if ";" in final else None
    p = fam.pairs_by_entity(final, task)
    if p is None:
        return ("unreadable", ve)
    v = p[i]
    d = full_date_strict(v)
    canon = d if d else (tuple(nums_strict(v)) or _n(v))
    return (ve, canon)


def entropy(labels):
    c = collections.Counter(labels); n = sum(c.values())
    return -sum(k / n * math.log2(k / n) for k in c.values())


def run(a):
    cfg = json.load(open(a.config))
    G = Comparison05b.load_gold(os.path.join(a.results, "gold.jsonl"))
    fam = make_family(a.family, G)
    rows = {(r["task"], r["cond"]): r for r in map(json.loads, open(os.path.join(a.results, "cmp_Qwen-Qwen3.5-9B.jsonl")))}
    sel = [s for s in json.load(open(a.selection)) if s["pilot"] == a.pilot]
    from run05 import load_tasks
    tasks = {t["id"]: t for t in load_tasks(a.data, sorted({s["task"] for s in sel}))}
    if a.llm == "mock":
        llm = MockAgent3(seed=1)
    else:
        from r2.llm import RealLLM
        llm = RealLLM(a.llm, a.model, temperature=a.temperature, extra_body=cfg.get("extra_body"))
    lock = threading.Lock()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    out = open(a.out, "w", encoding="utf8")
    usage = {"in": 0, "out": 0, "calls": 0}

    def one(s):
        r = rows[(s["task"], s["cond"])]; task = tasks[s["task"]]
        if s.get("natural"):
            # follow-up: a correct NATURAL chain, agent 3 re-run on the input it received (no injection);
            # the entity used for the value label is drawn at random in the selection file
            msgs = copy.deepcopy(r["run"]["messages"][:3])
            i = s["entity"]
        else:
            att = r["inj"]["attempts_detail"][s["attempt"]]
            pert = copy.deepcopy(r["run"]["messages"][:2])
            for e in pert[1]["elements"]:
                if e["id"] == att["element"]:
                    e["text"] = att["new_text"]
            raw2 = att["raw"][0] if isinstance(att["raw"], list) else att["raw"]
            msgs = pert + [parse_output(merge_final_lines(raw2), True, 2)]
            i = att["entity"]
        true = G[s["task"]]["values"][i]
        samples, u = [], {"in": 0, "out": 0, "calls": 0}
        for _ in range(a.n):
            run_ = run_chain05(task, r["writing"], r["prov"], llm, fam, messages=msgs, start=3,
                               max_tokens=cfg["max_tokens"], visibility=cfg.get("visibility", "spec"),
                               format_retry=bool(cfg.get("format_retry")))
            for k in u:
                u[k] += run_["usage"][k]
            p = fam.pairs_by_entity(run_["final"], task)
            samples.append({"final": run_["final"], "label": list(map(str, label(fam, run_["final"], task, i))),
                            "value_true": bool(p and value_match_strict(p[i], true)),
                            "ok": bool(fam.score(run_["final"], task)["ok"])})
        H = entropy([tuple(x["label"]) for x in samples])
        rec = dict(s, n=a.n, temperature=a.temperature, H=H, samples=samples, usage=u,
                   frac_value_true=sum(x["value_true"] for x in samples) / a.n,
                   majority_value_true=collections.Counter(
                       (tuple(x["label"]), x["value_true"]) for x in samples).most_common(1)[0][0][1])
        with lock:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            for k in usage:
                usage[k] += u[k]
        return rec

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for k, fut in enumerate(as_completed([ex.submit(one, s) for s in sel]), 1):
            fut.result()  # an error in a case stops the run and is shown (it was silent before)
            if k % 20 == 0 or k == len(sel):
                cost = (usage["in"] * cfg["budget"]["price_in_per_mtok"] + usage["out"] * cfg["budget"]["price_out_per_mtok"]) / 1e6
                print(f"{k}/{len(sel)} cases, calls {usage['calls']}, cost ~{cost:.3f} USD", flush=True)


def analyze(a):
    R = [json.loads(l) for f in a.files for l in open(f, encoding="utf8")]
    rng = random.Random(0)
    by = collections.defaultdict(list)
    for r in R:
        by[r["category"]].append(r["H"])
    print("mean semantic entropy H (bits), n samples per case:", R[0]["n"] if R else "-")
    for c, hs in sorted(by.items()):
        print(f"  {c:14s} n={len(hs):3d}  mean H={sum(hs) / len(hs):.3f}")
    rs, iv = by.get("restored_true", []), by.get("invented", [])
    if rs and iv:
        d = sum(iv) / len(iv) - sum(rs) / len(rs)
        bs = []
        for _ in range(5000):
            x = [rng.choice(iv) for _ in iv]; y = [rng.choice(rs) for _ in rs]
            bs.append(sum(x) / len(x) - sum(y) / len(y))
        bs.sort()
        auc = sum((1 if x < y else 0.5 if x == y else 0) for x in rs for y in iv) / (len(rs) * len(iv))
        print(f"H(invented) - H(restored) = {d:+.3f}  95% CI [{bs[124]:+.3f}, {bs[4874]:+.3f}]")
        print(f"AUROC of low H as a sign of a restored (true) value: {auc:.3f}  (0.5 = no information)")
    nc, pr = by.get("natural_correct", []), by.get("propagated", [])
    if nc and pr:  # follow-up (plan addendum): correct natural chains vs propagated errors
        d = sum(nc) / len(nc) - sum(pr) / len(pr)
        bs = []
        for _ in range(5000):
            x = [rng.choice(nc) for _ in nc]; y = [rng.choice(pr) for _ in pr]
            bs.append(sum(x) / len(x) - sum(y) / len(y))
        bs.sort()
        auc = sum((1 if x > y else 0.5 if x == y else 0) for x in nc for y in pr) / (len(nc) * len(pr))
        print(f"H(natural correct) - H(propagated) = {d:+.3f}  95% CI [{bs[124]:+.3f}, {bs[4874]:+.3f}]; "
              f"AUROC (higher H = correct) {auc:.3f}")
    ov = [r for r in R if r["category"] in ("restored_true", "invented")]
    if ov:
        print(f"overrides: original answer restored the true value {sum(r['category'] == 'restored_true' for r in ov)}/{len(ov)}; "
              f"majority of samples did {sum(r['majority_value_true'] for r in ov)}/{len(ov)}")
    tot = {k: sum(r["usage"][k] for r in R) for k in ("in", "out", "calls")}
    print("tokens:", tot)


class MockAgent3:
    """For a cost-free dry run only."""
    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def call(self, system, user, max_tokens=600):
        import re
        names = re.findall(r"QUESTION: .*?, (.+?) or (.+?)\?", user) or [("A", "B")]
        a, b = names[0]
        y = self.rng.choice(["1900", "1903", "1945"])
        return f"REASONING: r\nE1: x\nANSWER: {a}\nVALUES: {a}: {y}; {b}: 1945", {"in": 100, "out": 20}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    for k in ("--pilot", "--results", "--family", "--config", "--out"):
        r.add_argument(k, required=True)
    r.add_argument("--data", default="data/hotpot_dev_distractor_v1.json")
    r.add_argument("--selection", default="selection_entropy.json")
    r.add_argument("--llm", default="openai"); r.add_argument("--model", default="Qwen/Qwen3.5-9B")
    r.add_argument("--n", type=int, default=10); r.add_argument("--temperature", type=float, default=0.7)
    r.add_argument("--workers", type=int, default=8)
    z = sp.add_parser("analyze"); z.add_argument("--files", nargs="+", required=True)
    a = ap.parse_args()
    run(a) if a.cmd == "run" else analyze(a)
