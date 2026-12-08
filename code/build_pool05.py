#!/usr/bin/env python3
"""Pre-registration 05: build the candidate list ids_05.txt from the HotpotQA training split.

The pool is built as in 05b, here in one committed script:
  - type == "comparison",
  - the question matches the word pre-filter (prefilter_05b.txt, any line, case-insensitive),
  - the answer is not yes/no,
  - the id is in none of the --exclude files (all 05a/05b/05c candidates and every development id).
Then draw the first --n candidates with a fixed seed (random.Random(seed).sample(sorted(pool), n))
and write them one id per line to --out. Prints the eligible-pool size and the SHA-256 of the
written file; the SHA-256 is recorded in prereg/05_main_study.md at commit time.

  python3 build_pool05.py --data data/hotpot_train_v1.json \
      --exclude ids_05a.txt ids_05b.txt ids_05c.txt used_ids_05b_dev.txt used_ids_05_dev.txt \
      --n 330 --seed 20261210 --out ids_05.txt
"""
import argparse
import hashlib
import json
import random
import re


def load_prefilter(path):
    """One regex per non-blank line; a question is kept if it matches ANY of them (case-insensitive)."""
    pats = []
    for line in open(path, encoding="utf8"):
        line = line.rstrip("\n")
        if line.strip():
            pats.append(re.compile(line, re.I))
    if not pats:
        raise SystemExit(f"no patterns in {path}")
    return pats


def is_yes_no(answer):
    return (answer or "").strip().lower() in ("yes", "no")


def load_excluded(paths):
    out = set()
    for p in paths:
        for line in open(p, encoding="utf8"):
            if line.strip():
                out.add(line.strip())
    return out


def build_pool(data, pats, excluded):
    pool = []
    for r in data:
        if r.get("type") != "comparison":
            continue
        if is_yes_no(r.get("answer", "")):
            continue
        if not any(p.search(r.get("question", "")) for p in pats):
            continue
        if r["_id"] in excluded:
            continue
        pool.append(r["_id"])
    return sorted(set(pool))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="converted HotpotQA train JSON (convert_hotpot.py output)")
    ap.add_argument("--exclude", nargs="*", default=[], help="id files whose ids are removed from the pool")
    ap.add_argument("--prefilter", default="prefilter_05b.txt")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pats = load_prefilter(a.prefilter)
    excluded = load_excluded(a.exclude)
    data = json.load(open(a.data, encoding="utf8"))
    pool = build_pool(data, pats, excluded)
    if a.n > len(pool):
        raise SystemExit(f"pool has {len(pool)} eligible questions, fewer than --n {a.n}: widen the draw or the split")
    ids = random.Random(a.seed).sample(pool, a.n)
    with open(a.out, "w", encoding="utf8") as fh:
        fh.write("\n".join(ids) + "\n")
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()
    print(f"excluded {len(excluded)} ids | pool {len(pool)} eligible | drew {a.n} -> {a.out}")
    print(f"ids_05 SHA-256 {sha}")


if __name__ == "__main__":
    main()
