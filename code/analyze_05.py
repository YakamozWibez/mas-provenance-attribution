#!/usr/bin/env python3
"""Pre-registration 05: analysis of the judge's accuracy on the injected track.

Committed in the registration commit, BEFORE the judge is run. It reads the judge output
(judge05.py WITHOUT --pilot; it stores `truth`, `hit`, `hit_same_mistake`) and reports:

  Primary (two co-primary):
    H1a  sources help:            Delta_slip = J_slip - J_none, pooled over writing levels,
                                  paired by (question, level); gated: 95% CI lower bound > 0.
    H1b  help more when short:    (Delta_slip)_strong - (Delta_slip)_normal; gated: CI lower bound > 0.
  Secondary, confirmatory:
    H2   slip vs confusion:       J_slip - J_conf, paired within the rerun; gated: CI lower bound > 0.
         Delta_conf = J_conf - J_none: three-way verdict (helps / hurts / no effect-inconclusive).
  Secondary, descriptive (CIs, not gated):
    the 1/k bound; agent- vs element-level accuracy and hit_same_mistake; per-condition accuracy;
    the natural track.

Element-level `hit` is the primary metric. The judge is run without the correct answer.
CIs are 95% cluster bootstrap BY QUESTION (a question resampled with all its cases), 5,000
resamples, seed 4.

  python3 analyze_05.py RESULTS.jsonl JUDGE.jsonl LABELS.jsonl --out analysis_05.txt
  python3 analyze_05.py JUDGE.jsonl                 # judge output alone is enough for the hypotheses
"""
import argparse
import json
import random

LEVELS = ("normal", "light", "strong")
B = 5000
SEED = 4


def level_of(cond):
    return cond.split("+")[0]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def cluster_ci(per_task, agg, b=B, seed=SEED):
    """per_task: {task: [item, ...]}. agg: flat list of items -> float or None.
    Returns (point, lo, hi) with a 95% percentile CI, resampling TASKS with replacement."""
    tasks = sorted(per_task)
    flat_all = [x for t in tasks for x in per_task[t]]
    point = agg(flat_all)
    if point is None or not tasks:
        return (point, float("nan"), float("nan"))
    rng = random.Random(seed)
    n = len(tasks)
    boots = []
    for _ in range(b):
        flat = []
        for _ in range(n):
            flat.extend(per_task[tasks[rng.randrange(n)]])
        v = agg(flat)
        if v is not None:
            boots.append(v)
    boots.sort()
    lo = boots[int(0.025 * len(boots))]
    hi = boots[min(len(boots) - 1, int(0.975 * len(boots)))]
    return (point, lo, hi)


def gate_lo(ci):
    return "PASS" if ci[1] > 0 else "no"


def three_way(ci):
    if ci[1] > 0:
        return "helps"
    if ci[2] < 0:
        return "hurts"
    return "no effect / inconclusive"


# ---- indexing -------------------------------------------------------------

def collect(judge_rows):
    inj = [r for r in judge_rows if r.get("track") == "injected"]
    nat = [r for r in judge_rows if r.get("track") == "natural"]
    H = {}   # (task, level, arm) -> hit (int)
    K = {}   # (task, level, arm) -> k
    IND = {} # (task, level, arm) -> indistinguishable
    AG = {}  # (task, level, arm) -> agent-correct (j_agent == 1)
    SM = {}  # (task, level, arm) -> hit_same_mistake
    for r in inj:
        arm = r.get("kind")               # none / slip / confusion
        if arm not in ("none", "slip", "confusion"):
            continue
        key = (r["task"], level_of(r["cond"]), arm)
        H[key] = int(bool(r.get("hit")))
        K[key] = r.get("k")
        IND[key] = bool(r.get("indistinguishable"))
        AG[key] = int(r.get("j_agent") == 1)
        SM[key] = int(bool(r.get("hit_same_mistake")))
    return inj, nat, H, K, IND, AG, SM


# ---- hypotheses -----------------------------------------------------------

def h1a(H):
    """pooled slip effect, paired by (task, level)."""
    per_task = {}
    for (task, lvl, arm) in H:
        if arm != "slip":
            continue
        if (task, lvl, "none") in H:
            d = H[(task, lvl, "slip")] - H[(task, lvl, "none")]
            per_task.setdefault(task, []).append(d)
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def delta_slip_level(H, level):
    per_task = {}
    for (task, lvl, arm) in H:
        if arm == "slip" and lvl == level and (task, lvl, "none") in H:
            per_task.setdefault(task, []).append(H[(task, lvl, "slip")] - H[(task, lvl, "none")])
    return per_task


def h1b(H):
    """(Delta_slip)_strong - (Delta_slip)_normal. Items carry their level so the bootstrap keeps the
    two groups aligned per resample."""
    per_task = {}
    for level in ("strong", "normal"):
        for task, ds in delta_slip_level(H, level).items():
            for d in ds:
                per_task.setdefault(task, []).append((level, d))

    def agg(items):
        s = [d for lv, d in items if lv == "strong"]
        n = [d for lv, d in items if lv == "normal"]
        if not s or not n:
            return None
        return mean(s) - mean(n)

    return cluster_ci(per_task, agg)


def h2_slip_vs_conf(H):
    per_task = {}
    for (task, lvl, arm) in H:
        if arm == "slip" and (task, lvl, "confusion") in H:
            per_task.setdefault(task, []).append(H[(task, lvl, "slip")] - H[(task, lvl, "confusion")])
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def delta_conf(H):
    per_task = {}
    for (task, lvl, arm) in H:
        if arm == "confusion" and (task, lvl, "none") in H:
            per_task.setdefault(task, []).append(H[(task, lvl, "confusion")] - H[(task, lvl, "none")])
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def per_condition(H, AG, SM):
    """J (element-level), agent-level, same-mistake per (level, arm)."""
    out = {}
    for level in LEVELS:
        for arm in ("none", "slip", "confusion"):
            pt_h, pt_a, pt_s = {}, {}, {}
            for (task, lvl, a2), h in H.items():
                if lvl == level and a2 == arm:
                    pt_h.setdefault(task, []).append(h)
                    pt_a.setdefault(task, []).append(AG[(task, lvl, a2)])
                    pt_s.setdefault(task, []).append(SM[(task, lvl, a2)])
            if pt_h:
                out[(level, arm)] = {"n": sum(len(v) for v in pt_h.values()),
                                     "J": cluster_ci(pt_h, lambda xs: mean(xs) if xs else None),
                                     "agent": cluster_ci(pt_a, lambda xs: mean(xs) if xs else None),
                                     "same_mistake": cluster_ci(pt_s, lambda xs: mean(xs) if xs else None)}
    return out


def k_bound(H, K):
    """Among no-source injected cases: accuracy for k>=2 vs k==1 (diff gated below 0), and mean hit per k."""
    per_task, byk = {}, {}
    for (task, lvl, arm), h in H.items():
        if arm != "none":
            continue
        k = K.get((task, lvl, arm))
        if k is None:
            continue
        per_task.setdefault(task, []).append((k, h))
        byk.setdefault(k, []).append(h)

    def agg(items):
        hi = [h for k, h in items if k >= 2]
        lo = [h for k, h in items if k == 1]
        if not hi or not lo:
            return None
        return mean(hi) - mean(lo)

    diff = cluster_ci(per_task, agg)
    table = {k: (len(v), mean(v), 1.0 / k) for k, v in sorted(byk.items())}
    return diff, table


def natural(nat):
    per_task = {}
    conf, kinds = {}, {}
    for r in nat:
        per_task.setdefault(r["task"], []).append(int(bool(r.get("hit"))))
        conf[r.get("confirmation")] = conf.get(r.get("confirmation"), 0) + 1
        kinds[r.get("kind")] = kinds.get(r.get("kind"), 0) + 1
    J = cluster_ci(per_task, lambda xs: mean(xs) if xs else None) if per_task else (float("nan"),) * 3
    return {"n": sum(len(v) for v in per_task.values()), "J": J, "confirmation": conf, "kinds": kinds}


def analyze(judge_rows, cmp_rows=None, label_rows=None):
    inj, nat, H, K, IND, AG, SM = collect(judge_rows)
    n_ind = sum(1 for v in IND.values() if v)
    return {
        "n_injected_cases": len(inj),
        "indistinguishable_cases": n_ind,
        "H1a": h1a(H),
        "H1b": h1b(H),
        "H2_slip_vs_conf": h2_slip_vs_conf(H),
        "Delta_conf": delta_conf(H),
        "per_condition": per_condition(H, AG, SM),
        "k_bound": k_bound(H, K),
        "natural": natural(nat),
    }


# ---- report ---------------------------------------------------------------

def fmt(ci):
    return f"{ci[0]:+.3f} [{ci[1]:+.3f}, {ci[2]:+.3f}]"


def report(res):
    L = ["PRE-REGISTRATION 05 — ANALYSIS", "",
         f"injected judge cases: {res['n_injected_cases']}  (indistinguishable: {res['indistinguishable_cases']})",
         "",
         "PRIMARY (two co-primary; headline claim needs BOTH to pass; 95% cluster bootstrap by question)",
         f"  H1a  sources help (slip - none, pooled):            {fmt(res['H1a'])}   {gate_lo(res['H1a'])}",
         f"  H1b  more under short writing (strong - normal DiD): {fmt(res['H1b'])}   {gate_lo(res['H1b'])}",
         "",
         "SECONDARY, confirmatory",
         f"  H2   slip - confusion (within rerun):               {fmt(res['H2_slip_vs_conf'])}   {gate_lo(res['H2_slip_vs_conf'])}",
         f"  Delta_conf  confusion - none:                       {fmt(res['Delta_conf'])}   [{three_way(res['Delta_conf'])}]",
         "",
         "SECONDARY, descriptive",
         "  per-condition accuracy (element-level J; agent-level; same-mistake), n = cases:"]
    for level in LEVELS:
        for arm in ("none", "slip", "confusion"):
            c = res["per_condition"].get((level, arm))
            if c:
                L.append(f"    {level:7s} {arm:9s} n={c['n']:4d}  J {fmt(c['J'])}  agent {fmt(c['agent'])}  "
                         f"same {fmt(c['same_mistake'])}")
    diff, table = res["k_bound"]
    L.append(f"  1/k bound: no-source accuracy k>=2 minus k==1: {fmt(diff)}  (expected below 0: "
             f"{'PASS' if diff[2] < 0 else 'no'})")
    L.append("    mean hit per k (n, mean, 1/k):")
    for k, (n, m, inv) in table.items():
        L.append(f"      k={k:>4}: n={n:4d}  hit={m:.3f}  1/k={inv:.3f}")
    nt = res["natural"]
    L.append(f"  natural track (descriptive): n={nt['n']}  J {fmt(nt['J'])}")
    L.append(f"    confirmation: {nt['confirmation']}")
    L.append(f"    kinds: {nt['kinds']}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="JUDGE.jsonl, or RESULTS.jsonl JUDGE.jsonl LABELS.jsonl")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    # judge file is the one whose rows carry 'hit'/'truth' (or 'track'); accept it in any position
    rows_by_file = [[json.loads(l) for l in open(f, encoding="utf8")] for f in a.files]
    judge_rows = None
    for rows in rows_by_file:
        if rows and any(("hit" in r or "track" in r) for r in rows):
            judge_rows = rows
            break
    if judge_rows is None:
        raise SystemExit("no judge file found (rows with 'hit' or 'track')")
    res = analyze(judge_rows)
    txt = report(res)
    print(txt)
    if a.out:
        open(a.out, "w", encoding="utf8").write(txt + "\n")


if __name__ == "__main__":
    main()
