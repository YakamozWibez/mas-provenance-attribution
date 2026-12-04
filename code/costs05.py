"""Pre-registration 05b, criterion 9: total tokens and estimated cost of the pilot from its output files.

Every model call of the pilot records its tokens: agents and injected reruns (cmp_*.jsonl), gold (gold.jsonl),
labeller and replays (labels.jsonl), judge (judge_pilot.jsonl). Prices per million tokens are given on the
command line (Together price list on the day of the run). The estimate is checked against the provider's
usage page for the pilot, which is the figure reported for criterion 9.

  python costs05.py --dir results_05b --agents-in 0.17 --agents-out 0.25 --big-in 0.15 --big-out 0.60
"""
import argparse
import json
import os


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf8")] if os.path.exists(path) else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--agents-file", default="cmp_Qwen-Qwen3.5-9B.jsonl")
    ap.add_argument("--agents-in", type=float, required=True, help="USD per million input tokens, agent model")
    ap.add_argument("--agents-out", type=float, required=True)
    ap.add_argument("--big-in", type=float, required=True, help="USD per million input tokens, gold/labeller/judge model")
    ap.add_argument("--big-out", type=float, required=True)
    a = ap.parse_args()
    d = lambda f: os.path.join(a.dir, f)
    # audit 05b round 2: a missing file is an error, not a phase with zero cost (an empty file is zero cases)
    need = [a.agents_file, "gold.jsonl", "labels.jsonl", "judge_pilot.jsonl"]
    absent = [f for f in need if not os.path.exists(d(f))]
    if absent:
        raise SystemExit("MISSING output files (cost not computable): " + ", ".join(absent))
    ag = [0, 0]
    for r in load(d(a.agents_file)):
        ag[0] += r["tokens_in"]; ag[1] += r["tokens_out"]
    big = {"gold": [0, 0], "labeller": [0, 0], "judge": [0, 0]}
    missing = []
    for g in load(d("gold.jsonl")):
        u = g.get("usage")
        if u: big["gold"][0] += u["in"]; big["gold"][1] += u["out"]
        else: missing.append(("gold", g["id"]))
    for L in load(d("labels.jsonl")):
        u = L.get("labeller_usage")
        if u: big["labeller"][0] += u["in"]; big["labeller"][1] += u["out"]
        else: missing.append(("labeller", L["task"]))
        ru = L.get("replay_usage")
        if ru: ag[0] += ru["in"]; ag[1] += ru["out"]
    for j in load(d("judge_pilot.jsonl")):
        u = j.get("usage")
        if u: big["judge"][0] += u["in"]; big["judge"][1] += u["out"]
        else: missing.append(("judge", j["task"]))
    cost_ag = (ag[0] * a.agents_in + ag[1] * a.agents_out) / 1e6
    print(f"agents (runs, injected reruns, retries, label replays): in {ag[0]} out {ag[1]} -> {cost_ag:.3f} USD")
    tot = cost_ag
    for k, (i, o) in big.items():
        c = (i * a.big_in + o * a.big_out) / 1e6
        tot += c
        print(f"{k:9s}: in {i} out {o} -> {c:.3f} USD")
    print(f"TOTAL (estimate from the files): {tot:.3f} USD   calls without recorded tokens: {len(missing)}")
    print("Criterion 9 is the provider's usage page for the pilot; this estimate is the cross-check.")


if __name__ == "__main__":
    main()
