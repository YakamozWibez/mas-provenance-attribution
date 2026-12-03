"""Pre-registration 05: gold values for HotpotQA comparison questions.

The two compared entities and their supporting sentences come from the dataset
(supporting_facts). A strong model reads ONLY the question, the answer and the supporting
sentences of each entity, and writes the compared value of each entity, copied as written.
It also says whether the dataset's answer follows from those sentences (amendment 1: HotpotQA
contains labelling mistakes; questions where it does not are skipped and counted).
It also proposes, for each entity, an ALTERNATIVE value of the same kind taken verbatim from
the other (distractor) documents; it is used for injection only when the two values are equal.
Code then checks every output against the documents and marks what fails (column "checks").
Emme checks a random sample by hand (gold_check_30.md).

  python gold05.py --data data/hotpot_dev_distractor_v1.json --ids IDS.txt --out gold.jsonl \
                   --llm openai --model openai/gpt-oss-120b
  python gold05.py ... --llm mock          # code check, free
"""
import argparse
import json
import re
import sys

from r2.families import _norm
from r2.fam05 import nums

SYSTEM = (
    "You extract facts from documents. A question compares two things. For each of the two you get "
    "its name and the sentences that support the answer. Write the VALUE of the compared property "
    "for each thing, as a short phrase copied from its sentences (for example a date, a nationality, "
    "a number, a type). Then, for each thing, find in the OTHER documents a different value of the same "
    "kind (for example another date or another nationality), copied exactly, with the document title "
    "and the sentence number where it appears; write null if there is none. Finally, say whether the given "
    "ANSWER really follows from the two things' sentences (true or false): datasets contain mistakes. "
    "Also say what kind of answer it is: \"yes_no\", \"thing_1\" or \"thing_2\" (the answer names THING 1 or "
    "THING 2, possibly with another form of the name), or \"other\". Finally, say whether the compared "
    "property is PRECISE, i.e. a fact that can be checked without judgement (a date, a year, a number, a place, a "
    "nationality, a membership): true; or VAGUE (a type, a genre, a role, a description): false.\n"
    'Answer with JSON only: {"property": "...", "values": ["<value 1>", "<value 2>"], '
    '"alt": [{"value": "...", "title": "...", "sentence": <n>} or null, {...} or null], "answer_follows": true or false, '
    '"answer_type": "yes_no" | "thing_1" | "thing_2" | "other", "property_precise": true or false}'
)


def entities_and_support(task_row):
    ctx = {t: s for t, s in task_row["context"]}
    titles, support = [], {}
    for t, i in task_row["supporting_facts"]:
        if t not in support:
            titles.append(t); support[t] = []
        if i < len(ctx.get(t, [])):
            support[t].append([t, i])
    return titles, support, ctx


def user_prompt(task_row, titles, support, ctx):
    lines = [f"QUESTION: {task_row['question']}", f"ANSWER: {task_row['answer']}", ""]
    for k, t in enumerate(titles[:2], 1):
        lines.append(f"THING {k}: {t}")
        for _, i in support[t]:
            lines.append(f"  - {ctx[t][i].strip()}")
    lines.append("\nOTHER DOCUMENTS (sentence numbers in brackets):")
    for t, sents in task_row["context"]:
        if t in titles[:2]:
            continue
        lines.append(f"({t}) " + " ".join(f"[{i}] {s.strip()}" for i, s in enumerate(sents) if s.strip()))
    return "\n".join(lines)


def parse(text):
    for m in reversed(list(re.finditer(r"\{.*\}", text or "", flags=re.S))):
        try:
            return json.loads(m.group(0))
        except Exception:
            continue
    return None


def in_text(value, text):
    v, t = _norm(value), _norm(text)
    if v and re.search(rf"\b{re.escape(v)}\b", t):
        return True
    n = nums(value)
    return bool(n) and set(n) <= set(nums(text))


def build(task_row, out_json):
    titles, support, ctx = entities_and_support(task_row)
    rec = {"id": task_row["_id"], "question": task_row["question"], "answer": task_row["answer"],
           "entities": titles[:2], "support": [support[t] for t in titles[:2]], "checks": []}
    if len(titles) != 2:
        rec["checks"].append(f"supporting facts name {len(titles)} documents, not 2")
    if not out_json:
        rec["checks"].append("model output not parsable")
        return rec
    vals = [str(v).strip() if v is not None else "" for v in list(out_json.get("values") or [])]
    rec["property"] = out_json.get("property")
    rec["values"] = vals[:2]
    if len(vals) != 2 or not all(vals):
        rec["checks"].append(f"expected two non-empty values, got {len(vals)}")
    at = out_json.get("answer_type")
    rec["answer_type"] = at
    if at in ("thing_1", "thing_2"):
        rec["answer_entity"] = 0 if at == "thing_1" else 1
    elif at != "yes_no":
        rec["checks"].append("the answer is neither yes/no nor one of the two things (amendment 1)")
    if at == "yes_no" and _norm(task_row["answer"]) not in ("yes", "no"):
        rec["checks"].append("answer type yes_no but the answer is not yes or no")
    if out_json.get("property_precise") is not True:
        rec["checks"].append("the compared property is not precise (amendment 1)")
    if out_json.get("answer_follows") is not True:
        rec["checks"].append("the dataset answer does not follow from the supporting sentences (amendment 1)")
    if len(set(titles[:2])) != 2:
        rec["checks"].append("the two entities are not distinct")
    for k, (t, v) in enumerate(zip(titles[:2], vals)):
        sent = " ".join(ctx[t][i] for _, i in support[t])
        if not v or not in_text(str(v), sent):
            rec["checks"].append(f"value {k + 1} not found in its supporting sentences")
    alts = []
    for a in list(out_json.get("alt") or [None, None])[:2]:
        if not a:
            alts.append(None); continue
        t, i, v = a.get("title"), a.get("sentence"), a.get("value")
        ok = (t in ctx and t not in titles[:2] and isinstance(i, int) and i < len(ctx[t])
              and v and in_text(str(v), ctx[t][i]))
        alts.append({"value": v, "sentence": [t, i]} if ok else None)
    rec["alt"] = alts
    return rec


class MockGold:
    """Code check only: value = first 4-digit year, else first capitalised word, of each support."""

    def call(self, system, user, max_tokens=0):
        things = re.findall(r"THING \d: .*\n((?:  - .*\n?)+)", user)
        vals = []
        for block in things:
            y = re.findall(r"\b1[0-9]{3}\b|\b20[0-9]{2}\b", block)
            w = re.findall(r"\b(?:[A-Z][a-z]+an|[A-Z][a-z]+ish|[A-Z][a-z]+ese)\b", block)
            vals.append(y[0] if y else None)  # no year: the check fails, the question is skipped
        return json.dumps({"property": "mock", "values": vals, "alt": [None, None], "answer_follows": True,
                           "answer_type": "thing_1", "property_precise": True}), {"in": 0, "out": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--ids", required=True, help="file with one HotpotQA id per line")
    ap.add_argument("--out", required=True)
    ap.add_argument("--llm", default="mock")
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--max-tokens", type=int, default=3000)
    a = ap.parse_args()
    rows = {r["_id"]: r for r in json.load(open(a.data, encoding="utf8"))}
    ids = [l.strip() for l in open(a.ids) if l.strip()]
    if a.llm == "mock":
        llm = MockGold()
    else:
        from r2.llm import RealLLM
        llm = RealLLM(a.llm, a.model)
    n_bad = 0
    with open(a.out, "w", encoding="utf8") as f:
        for k, i in enumerate(ids, 1):
            r = rows[i]
            titles, support, ctx = entities_and_support(r)
            text, _ = llm.call(SYSTEM, user_prompt(r, titles, support, ctx), max_tokens=a.max_tokens)
            rec = build(r, parse(text))
            n_bad += bool(rec["checks"])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if k % 25 == 0:
                print(f"{k}/{len(ids)} done, {n_bad} with failed checks", file=sys.stderr)
    print(f"{len(ids)} questions, {n_bad} with failed checks -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
