#!/usr/bin/env python3
"""Pre-registration 05: analysis of the judge's accuracy on the injected track.

Committed in the registration commit, BEFORE the judge is run (judge05.py WITHOUT --pilot stores
`truth`, `hit`, `hit_same_mistake`). Reports:

  Primary (two co-primary; the joint claim needs BOTH):
    H1a  sources help:          Delta_slip = J_slip - J_none, pooled over levels, paired by (question, level);
                                gated: 95% CI lower bound > 0.
    H1b  more when short:       within-QUADRUPLE difference-in-differences (d_strong - d_normal on the SAME
                                questions, decisive in all four of strong/strong+prov/normal/normal+prov);
                                gated: 95% CI lower bound > 0 AND at least 91 quadruples, else INCONCLUSIVE.
                                A marginal-difference version is reported as sensitivity only (NOT gated).
  Secondary, confirmatory:  H2 slip - confusion (within rerun); Delta_conf (three-way).
  Secondary, descriptive:   slip effect at light; per-condition accuracy; the 1/k table; the natural track.

Amendment of 8 December 2026 (after the ChatGPT audit of commit 3957128, BEFORE any 05 run; no 05
judge output existed): H1b was computing a difference of MARGINAL means on possibly different question
sets and report() printed PASS regardless of the quadruple count. Both are fixed here; the old marginal
estimate is kept as a labelled sensitivity.

Element-level `hit` is the primary metric; the judge is run without the correct answer.
CIs: 95% cluster bootstrap BY QUESTION, 5,000 resamples, seed 4.

  python3 analyze_05.py RESULTS.jsonl JUDGE.jsonl LABELS.jsonl --out analysis_05.txt
  python3 analyze_05.py JUDGE.jsonl [--exclude-flagged flagged.json]
"""
import argparse
import json
import random

LEVELS = ("normal", "light", "strong")
B = 5000
SEED = 4
H1B_MIN_QUADRUPLES = 91  # pre-registration 05: below this, H1b is inconclusive (power calc, prereg sample size)


def level_of(cond):
    return cond.split("+")[0]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def cluster_ci(per_task, agg, b=B, seed=SEED):
    """per_task: {task: [item, ...]}. agg: flat list of items -> float or None.
    95% percentile CI, resampling TASKS (questions) with replacement."""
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
    return "PASS" if (ci[0] is not None and ci[1] > 0) else "no"


def three_way(ci):
    if ci[0] is None:
        return "inconclusive (no data)"
    if ci[1] > 0:
        return "helps"
    if ci[2] < 0:
        return "hurts"
    return "no effect / inconclusive"


# ---- indexing -------------------------------------------------------------

def collect(judge_rows):
    inj = [r for r in judge_rows if r.get("track") == "injected"]
    nat = [r for r in judge_rows if r.get("track") == "natural"]
    H, K, IND, AG, SM = {}, {}, {}, {}, {}
    dups = missing_hit = 0
    for r in inj:
        arm = r.get("kind")
        if arm not in ("none", "slip", "confusion"):
            continue
        if "hit" not in r:
            missing_hit += 1
        key = (r["task"], level_of(r["cond"]), arm)
        if key in H:
            dups += 1
        H[key] = int(bool(r.get("hit")))
        K[key] = r.get("k")
        IND[key] = bool(r.get("indistinguishable"))
        AG[key] = int(r.get("j_agent") == 1)
        SM[key] = int(bool(r.get("hit_same_mistake")))
    return inj, nat, H, K, IND, AG, SM, {"duplicate_keys": dups, "missing_hit": missing_hit}


# ---- hypotheses -----------------------------------------------------------

def slip_delta(H, task, level):
    """0/1 slip-minus-none delta for one (task, level), or None if not paired there."""
    if (task, level, "slip") in H and (task, level, "none") in H:
        return H[(task, level, "slip")] - H[(task, level, "none")]
    return None


def tasks_with_slip(H):
    return sorted({t for (t, lv, arm) in H if arm == "slip"})


def h1a(H):
    """pooled slip effect, paired by (task, level)."""
    per_task = {}
    for t in tasks_with_slip(H):
        for lv in LEVELS:
            d = slip_delta(H, t, lv)
            if d is not None:
                per_task.setdefault(t, []).append(d)
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def h1b_quadruples(H):
    """within-quadruple DiD: tasks with a slip-none delta in BOTH strong and normal; per task
    DiD = d_strong - d_normal; mean over quadruples, cluster bootstrap by task. Returns (ci, n_quad)."""
    per_task = {}
    for t in tasks_with_slip(H):
        ds, dn = slip_delta(H, t, "strong"), slip_delta(H, t, "normal")
        if ds is not None and dn is not None:
            per_task.setdefault(t, []).append(ds - dn)
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None), len(per_task)


def h1b_marginal(H):
    """SENSITIVITY ONLY (not gated): difference of marginal slip effects (strong set minus normal set),
    which can mix different question sets -- the pre-amendment estimate, kept for transparency."""
    per_task = {}
    for t in tasks_with_slip(H):
        for lv in ("strong", "normal"):
            d = slip_delta(H, t, lv)
            if d is not None:
                per_task.setdefault(t, []).append((lv, d))

    def agg(items):
        s = [d for lv, d in items if lv == "strong"]
        n = [d for lv, d in items if lv == "normal"]
        if not s or not n:
            return None
        return mean(s) - mean(n)

    return cluster_ci(per_task, agg)


def h1b_verdict(ci, n_quad):
    if n_quad < H1B_MIN_QUADRUPLES:
        return f"inconclusive (quadruples {n_quad} < {H1B_MIN_QUADRUPLES})"
    if ci[0] is None:
        return "inconclusive (no data)"
    return "PASS" if ci[1] > 0 else "no"


def slip_effect_level(H, level):
    per_task = {}
    for t in tasks_with_slip(H):
        d = slip_delta(H, t, level)
        if d is not None:
            per_task.setdefault(t, []).append(d)
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def h2_slip_vs_conf(H):
    per_task = {}
    for (t, lv, arm) in list(H):
        if arm == "slip" and (t, lv, "confusion") in H:
            per_task.setdefault(t, []).append(H[(t, lv, "slip")] - H[(t, lv, "confusion")])
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def delta_conf(H):
    per_task = {}
    for (t, lv, arm) in list(H):
        if arm == "confusion" and (t, lv, "none") in H:
            per_task.setdefault(t, []).append(H[(t, lv, "confusion")] - H[(t, lv, "none")])
    return cluster_ci(per_task, lambda xs: mean(xs) if xs else None)


def per_condition(H, AG, SM):
    out = {}
    for level in LEVELS:
        for arm in ("none", "slip", "confusion"):
            ph, pa, ps = {}, {}, {}
            for (t, lv, a2), h in H.items():
                if lv == level and a2 == arm:
                    ph.setdefault(t, []).append(h)
                    pa.setdefault(t, []).append(AG[(t, lv, a2)])
                    ps.setdefault(t, []).append(SM[(t, lv, a2)])
            if ph:
                out[(level, arm)] = {"n": sum(len(v) for v in ph.values()),
                                     "J": cluster_ci(ph, lambda xs: mean(xs) if xs else None),
                                     "agent": cluster_ci(pa, lambda xs: mean(xs) if xs else None),
                                     "same_mistake": cluster_ci(ps, lambda xs: mean(xs) if xs else None)}
    return out


def k_bound(H, K):
    per_task, byk = {}, {}
    for (t, lv, arm), h in H.items():
        if arm != "none":
            continue
        k = K.get((t, lv, arm))
        if k is None:
            continue
        per_task.setdefault(t, []).append((k, h))
        byk.setdefault(k, []).append(h)

    def agg(items):
        hi = [h for k, h in items if k >= 2]
        lo = [h for k, h in items if k == 1]
        if not hi or not lo:
            return None
        return mean(hi) - mean(lo)

    return cluster_ci(per_task, agg), {k: (len(v), mean(v), 1.0 / k) for k, v in sorted(byk.items())}


def natural(nat, label_rows=None):
    per_task = {}
    for r in nat:
        per_task.setdefault(r["task"], []).append(int(bool(r.get("hit"))))
    J = cluster_ci(per_task, lambda xs: mean(xs) if xs else None) if per_task else (float("nan"),) * 3
    out = {"judged": sum(len(v) for v in per_task.values()), "J": J}
    if label_rows is not None:
        status = {}
        for L in label_rows:
            s = L.get("status") or L.get("confirmation")
            status[s] = status.get(s, 0) + 1
        confirmed = sum(status.get(k, 0) for k in ("confirmed", "confirmed-joint", "confirmed_joint"))
        out.update(labels_total=sum(status.values()), labels_confirmed=confirmed, status=status)
    return out


def filter_excluded(judge_rows, flagged):
    """drop injected judge rows whose (task, cond) is flagged as two-origin by the manual judge check."""
    if not flagged:
        return judge_rows
    fset = {(f["task"], f["cond"]) for f in flagged}
    return [r for r in judge_rows if not (r.get("track") == "injected" and (r.get("task"), r.get("cond")) in fset)]


def analyze(judge_rows, cmp_rows=None, label_rows=None):
    inj, nat, H, K, IND, AG, SM, diag = collect(judge_rows)
    h1b_ci, n_quad = h1b_quadruples(H)
    kdiff, ktable = k_bound(H, K)
    res = {
        "n_injected_cases": len(inj),
        "indistinguishable_cases": sum(1 for v in IND.values() if v),
        "diagnostics": diag,
        "H1a": h1a(H),
        "H1b": h1b_ci,
        "H1b_n_quadruples": n_quad,
        "H1b_marginal": h1b_marginal(H),
        "H2_slip_vs_conf": h2_slip_vs_conf(H),
        "Delta_conf": delta_conf(H),
        "slip_effect_light": slip_effect_level(H, "light"),
        "per_condition": per_condition(H, AG, SM),
        "k_bound": (kdiff, ktable),
        "natural": natural(nat, label_rows),
    }
    res["H1b_verdict"] = h1b_verdict(h1b_ci, n_quad)
    res["joint_primary"] = "PASS" if (gate_lo(res["H1a"]) == "PASS" and res["H1b_verdict"] == "PASS") else "no"
    return res


# ---- report ---------------------------------------------------------------

def fmt(ci):
    if ci is None or ci[0] is None:
        return "n/a (not estimable)"
    return f"{ci[0]:+.3f} [{ci[1]:+.3f}, {ci[2]:+.3f}]"


def report(res):
    d = res["diagnostics"]
    L = ["PRE-REGISTRATION 05 — ANALYSIS", "",
         f"injected judge cases: {res['n_injected_cases']}  (indistinguishable: {res['indistinguishable_cases']}; "
         f"duplicate keys: {d['duplicate_keys']}; rows missing hit: {d['missing_hit']})",
         "",
         "PRIMARY (two co-primary; the joint claim 'sources help, more under short writing' needs BOTH)",
         f"  H1a  sources help (slip - none, pooled):            {fmt(res['H1a'])}   {gate_lo(res['H1a'])}",
         f"  H1b  within-quadruple DiD (strong - normal):        {fmt(res['H1b'])}   [{res['H1b_verdict']}]   "
         f"quadruples={res['H1b_n_quadruples']}",
         f"       H1b sensitivity (marginal diff, NOT gated):    {fmt(res['H1b_marginal'])}",
         f"  JOINT primary claim (H1a AND H1b):                  {res['joint_primary']}",
         "",
         "SECONDARY, confirmatory",
         f"  H2   slip - confusion (within rerun):               {fmt(res['H2_slip_vs_conf'])}   {gate_lo(res['H2_slip_vs_conf'])}",
         f"  Delta_conf  confusion - none:                       {fmt(res['Delta_conf'])}   [{three_way(res['Delta_conf'])}]",
         "",
         "SECONDARY, descriptive",
         f"  slip effect at light (not gated):                   {fmt(res['slip_effect_light'])}",
         "  per-condition accuracy (element-level J; agent-level; same-mistake), n = cases:"]
    for level in LEVELS:
        for arm in ("none", "slip", "confusion"):
            c = res["per_condition"].get((level, arm))
            if c:
                L.append(f"    {level:7s} {arm:9s} n={c['n']:4d}  J {fmt(c['J'])}  agent {fmt(c['agent'])}  "
                         f"same {fmt(c['same_mistake'])}")
    kdiff, ktable = res["k_bound"]
    L.append(f"  1/k bound (descriptive): no-source accuracy k>=2 minus k==1: {fmt(kdiff)}")
    L.append("    mean hit per k (n, mean, 1/k):")
    for k, (n, m, inv) in ktable.items():
        L.append(f"      k={k:>4}: n={n:4d}  hit={m:.3f}  1/k={inv:.3f}")
    nt = res["natural"]
    extra = (f"  (labels: {nt['labels_confirmed']} confirmed of {nt['labels_total']} natural errors)"
             if "labels_total" in nt else "")
    L.append(f"  natural track (descriptive): judged={nt['judged']}  J {fmt(nt['J'])}{extra}")
    if "status" in nt:
        L.append(f"    label status: {nt['status']}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="JUDGE.jsonl, or RESULTS.jsonl JUDGE.jsonl LABELS.jsonl")
    ap.add_argument("--out", default=None)
    ap.add_argument("--exclude-flagged", dest="exclude_flagged", default=None,
                    help="JSON list of {task, cond} (two-origin cases from the manual judge check) to drop; "
                         "the analysis is reported again on the cleaned set as a sensitivity")
    a = ap.parse_args()
    loaded = [[json.loads(l) for l in open(f, encoding="utf8")] for f in a.files]
    judge_rows = next((rows for rows in loaded if rows and any(("hit" in r or "track" in r) for r in rows)), None)
    label_rows = next((rows for rows in loaded
                       if rows and any(("status" in r) for r in rows) and not any("hit" in r for r in rows)), None)
    if judge_rows is None:
        raise SystemExit("no judge file found (rows with 'hit' or 'track')")
    txt = report(analyze(judge_rows, label_rows=label_rows))
    if a.exclude_flagged:
        flagged = json.load(open(a.exclude_flagged, encoding="utf8"))
        txt += ("\n\n" + "=" * 60 + "\nSENSITIVITY: manually-flagged two-origin cases removed\n" + "=" * 60
                + "\n" + report(analyze(filter_excluded(judge_rows, flagged), label_rows=label_rows)))
    print(txt)
    if a.out:
        open(a.out, "w", encoding="utf8").write(txt + "\n")


if __name__ == "__main__":
    main()
