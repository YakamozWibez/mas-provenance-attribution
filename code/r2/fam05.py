"""Pre-registration 05: HotpotQA comparison questions.

The final answer must state the verdict AND the two compared values:
    FINAL: <answer>; <first entity>: <its value>; <second entity>: <its value>
A chain is correct only if the verdict and both values are correct, so a wrong value
cannot hide behind a lucky yes/no (or A/B) verdict.

Gold values come from the supporting sentences (gold05.py, a strong model, checked by hand
on a sample). Scoring: a deterministic rule first; cases the rule cannot settle are marked
"uncertain" and, if a scorer model is given, settled by it. Every decision records its method.
"""
import json
import re
import unicodedata

from .families import QAFamily, _norm

MONTHS = ("january february march april may june july august september october november "
          "december").split()
NUMW = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven "
                                     "twelve thirteen fourteen fifteen sixteen seventeen eighteen "
                                     "nineteen twenty".split())}
NEG = re.compile(r"\b(not|neither|nor|none|no one)\b")


def _n(s):
    """_norm plus: accents removed (al-Karajī = al-Karaji) and hyphens/dashes as spaces."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return _norm(re.sub(r"[-‐-―]", " ", s))


def nums(s):
    """Numbers in a string, number words included (four -> 4)."""
    out = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", s or "") if x.replace(",", "").isdigit()]
    out += [NUMW[w] for w in _norm(s or "").split() if w in NUMW]
    return out


def name_match(a, b):
    """Two names refer to the same entity: same normalised text, one contained in the other,
    or the same last word plus a shared first initial (D. Ross Lederman ~ David Ross Lederman)."""
    # amendment 1: a qualifier in brackets is not part of the name ("Michael Casey (poet)")
    x, y = _n(re.sub(r"\([^)]*\)", " ", a or "")), _n(re.sub(r"\([^)]*\)", " ", b or ""))
    if not x or not y:
        return False
    if x == y or re.search(rf"\b{re.escape(x)}\b", y) or re.search(rf"\b{re.escape(y)}\b", x):
        return True
    xs, ys = x.split(), y.split()
    return xs[-1] == ys[-1] and xs[0][0] == ys[0][0]


def parse_final(final):
    """'yes; Ed Wood: American; Scott Derrickson: American' -> ('yes', [(name, value), ...]).
    Also accepts names and values alternating without colons (amendment 1):
    'Doris Lessing; Doris Lessing; 1919; Philip K. Dick; 1928' or 'Doris Lessing; 1919; Philip K. Dick; 1928'
    (in the second form the verdict is also the first name)."""
    parts = [p.strip() for p in re.split(r"[;\n]", final or "") if p.strip()]
    if not parts:
        return None, []
    verdict, rest = parts[0], parts[1:]
    if rest and all(":" in p for p in rest):
        return verdict, [tuple(x.strip() for x in p.split(":", 1)) for p in rest]
    plain = [p for p in rest if ":" not in p]
    pairs = [tuple(x.strip() for x in p.split(":", 1)) for p in rest if ":" in p]
    if plain and not pairs:
        if len(plain) % 2 == 0:  # name; value; name; value
            pairs = list(zip(plain[0::2], plain[1::2]))
        elif len(plain) % 2 == 1:  # verdict doubles as the first name: name; value; name; value
            seq = [verdict] + plain
            pairs = list(zip(seq[0::2], seq[1::2]))
    return verdict, pairs


MON_RE = re.compile(r"\b(" + "|".join(MONTHS) + r")\b")


def months(s):
    return set(MON_RE.findall(_n(s)))


def full_date(s):
    """(day, month, year) if s holds a full date in 'D Month YYYY' or 'Month D, YYYY' form."""
    t = _n(s)
    m = re.search(r"\b(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{3,4})\b", t)
    if m:
        return int(m.group(1)), m.group(2), int(m.group(3))
    m = re.search(r"\b(" + "|".join(MONTHS) + r") (\d{1,2}) (\d{3,4})\b", t)
    if m:
        return int(m.group(2)), m.group(1), int(m.group(3))
    return None


def value_match(pred, gold):
    """True / False / None (= uncertain, to be settled by the scorer model)."""
    p, g = _n(pred), _n(gold)
    if not p:
        return False
    # dates: a full date must agree in day, month and year; a month written must be the gold month
    dp, dg = full_date(pred), full_date(gold)
    if dp and dg:
        return dp == dg
    mp, mg = months(pred), months(gold)
    if mp and mg and mp != mg:
        return False
    if mp and not mg:
        return None
    if NEG.search(p) and not NEG.search(g):
        return False  # "not American" must not match "American"
    gn, pn = nums(gold), nums(pred)
    if p == g or re.search(rf"\b{re.escape(g)}\b", p):
        return True
    # a shorter written value counts only if it keeps the key number (the year of a date)
    if re.search(rf"\b{re.escape(p)}\b", g) and (not gn or (pn and max(gn) in pn)):
        return True
    if gn:
        # numeric facts (dates, counts): every number written must be a gold number,
        # and the year (largest number) must be there
        if pn and set(pn) <= set(gn) and max(gn) in pn:
            return True
        if pn and not (set(pn) & set(gn)):
            return False
        return None
    return None


class Comparison05(QAFamily):
    name = "qa_comparison"
    header0 = "DOCUMENTS AND QUESTION"
    ROLES = {
        1: ("reader", "Read the documents and the question. The question compares two things. For each of "
                      "the two, extract the fact needed for the comparison, one item per fact. Do not answer "
                      "the question."),
        2: ("comparer", "Using the reader's facts, compare the two things step by step. Each step must say "
                        "what follows from the facts it uses."),
        3: ("answerer", "Check the previous agents' steps and give the final answer."),
    }
    FINAL_HINT = ("<the direct answer to the QUESTION: for a who/which question, the name of the thing it asks for; "
                  "for a yes/no question, yes or no>; <first thing compared>: <its value>; <second thing compared>: <its value>")

    def __init__(self, gold=None):
        self.gold = gold or {}

    @staticmethod
    def load_gold(path):
        return {r["id"]: r for r in map(json.loads, open(path, encoding="utf8"))}

    # ---------------------------------------------------------------- task input
    def sentence_ids(self, task):
        """(title, sent_index) -> M0 element id, following task_message's order."""
        out, k = {}, 0
        for title, sents in task["context"]:
            for i, s in enumerate(sents):
                if s.strip():
                    k += 1
                    out[(title, i)] = f"M0.E{k}"
        return out

    # ---------------------------------------------------------------- scoring
    def verdict_ok(self, verdict, task):
        g = task["answer"]
        v = _n(verdict or "")
        if not v:
            return False
        if _n(g) in ("yes", "no"):  # the verdict must say yes or no, and not both
            said = {w for w in v.split() if w in ("yes", "no")}
            return said == {_n(g)}
        if NEG.search(v):
            return False
        G = self.gold.get(task["id"])
        if G and G.get("answer_entity") in (0, 1):  # amendment 1: the gold says which of the two is the answer
            pi = [i for i, e in enumerate(G["entities"]) if name_match(e, verdict)]
            return pi == [G["answer_entity"]]
        if G:  # A-or-B answers: which of the two entities is named?
            gi = [i for i, e in enumerate(G["entities"]) if name_match(e, g)]
            pi = [i for i, e in enumerate(G["entities"]) if name_match(e, verdict)]
            if len(gi) == 1 and len(pi) == 1:
                return gi == pi
        return super().answer_ok(verdict, task)

    def score(self, final, task, scorer=None):
        """dict(ok, verdict_ok, values_ok, uncertain, method)."""
        if final is None or not str(final).strip():
            return {"ok": False, "verdict_ok": False, "values_ok": False, "uncertain": False, "method": "no_final"}
        verdict, pairs = parse_final(final)
        vok = self.verdict_ok(verdict, task)
        G = self.gold.get(task["id"])
        if not G:
            return {"ok": vok, "verdict_ok": vok, "values_ok": None, "uncertain": False, "method": "verdict_only"}
        # amendment 1: a final line without a verdict, or without a value for each of the two things, is
        # INCOMPLETE (a separate outcome, like a missing answer), not a wrong answer
        has_verdict = bool(verdict) and ":" not in verdict
        found = [[v for n, v in pairs if name_match(n, ent)] for ent in G["entities"]]
        if not has_verdict or not all(found):
            return {"ok": False, "verdict_ok": vok if has_verdict else False, "values_ok": False,
                    "uncertain": False, "method": "incomplete", "incomplete": True}
        res, unc = [], []
        for ent, gval, match in zip(G["entities"], G["values"], found):
            m = value_match(match[0], gval)
            if m is None:
                unc.append((ent, match[0], gval))
            res.append(m)
        method = "rule"
        if unc and scorer is not None:
            settled = scorer.judge_values(task, unc)
            res = [settled.get(e, False) if r is None else r for e, r in zip(G["entities"], res)]
            method = "rule+scorer"
        values_ok = all(r is True for r in res)
        return {"ok": bool(vok and values_ok), "verdict_ok": vok, "values_ok": values_ok,
                "uncertain": bool(unc) and scorer is None, "method": method,
                "uncertain_items": [list(u) for u in unc]}

    def answer_ok(self, final, task):
        return self.score(final, task)["ok"]


SCORER_SYSTEM = (
    "You check answers against reference facts. For each item you get a thing, the reference value of "
    "a property of that thing (from the documents), and a value written by a system. Decide whether the "
    "written value states the same fact as the reference (different wording, abbreviations, partial dates "
    "that agree, or number words are fine; a different or contradicting fact is not).\n"
    'Answer with JSON only: {"<thing>": true or false, ...}'
)


class Scorer:
    """Settles values the rule marks uncertain. `llm` has .call(system, user, max_tokens)."""

    def __init__(self, llm, max_tokens=2000):
        self.llm, self.max_tokens = llm, max_tokens
        self.log = []

    def judge_values(self, task, items):
        user = f"QUESTION: {task['question']}\n" + "\n".join(
            f"- thing: {e}\n  reference: {g}\n  written: {p}" for e, p, g in items)
        text, _ = self.llm.call(SCORER_SYSTEM, user, max_tokens=self.max_tokens)
        out = {}
        for m in reversed(list(re.finditer(r"\{[^{}]*\}", text or ""))):
            try:
                d = json.loads(m.group(0))
            except Exception:
                continue
            for e, _, _ in items:
                hit = [v for k, v in d.items() if name_match(k, e)]
                out[e] = bool(hit and hit[0] is True)
            break
        self.log.append({"task": task["id"], "items": [list(i) for i in items], "raw": text, "decision": out})
        return out


class MockScorer:
    """Code check only: a value is right if, normalised, it equals the reference."""

    def __init__(self):
        self.log = []

    def judge_values(self, task, items):
        return {e: _norm(p) == _norm(g) for e, p, g in items}
