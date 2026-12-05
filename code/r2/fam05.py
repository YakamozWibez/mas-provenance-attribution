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


# ====================================================================== pre-registration 05b
# Audits of 4 Dec 2026 (docs/audit_05b.md), rounds 1 and 2. The 05a functions above are unchanged.
#
# Grammar of a 05b final line (after merging the ANSWER and VALUES lines):
#     <verdict>; <name>: <value>; <name>: <value>
# exactly three parts separated by ';'. Each pair is split at its LAST colon (names may contain colons).
# Values are dates or numbers. Supported: digits with sign and decimals; thousands separators in groups of
# three; thousand/million/billion; number words up to ninety-nine and "N hundred"; full dates
# "12 March 1950", "March 12, 1950", "1950-03-12"; month and year; year. Units: see UNITS.
_NUM_RE = re.compile(r"(?<![A-Za-z\d.,])([-−]?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:\s*(thousand|million|billion)\b)?")
_MULT = {"thousand": 1e3, "million": 1e6, "billion": 1e9}
_UNITW = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                     "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if i >= 2}


def _word_numbers(s):
    """Number words: 'six' 6, 'thirty' 30, 'forty-two' 42, 'two hundred' 200, 'two hundred and five' 205."""
    out, cur, seen = [], 0, False
    toks = _n(s or "").split() + ["<end>"]
    for k, w in enumerate(toks):
        if w in _UNITW:
            cur, seen = cur + _UNITW[w], True
        elif w in _TENS:
            cur, seen = cur + _TENS[w], True
        elif w == "hundred" and seen:
            cur *= 100
        elif w == "and" and seen and k + 1 < len(toks) and (toks[k + 1] in _UNITW or toks[k + 1] in _TENS):
            continue
        else:
            if seen:
                out.append(float(cur))
            cur, seen = 0, False
    return out


def malformed_number(s):
    """A comma between digits that is not a thousands separator (12,34 or 1,5): the value is malformed."""
    return any(len(g) != 3 for g in re.findall(r"\d,(\d+)", s or ""))


def nums_strict(s):
    """05b numbers: sign and decimals kept (-3 != 3, 3.50 == 3.5), thousands separators only in groups
    of three, 'million' etc. applied, a number glued to letters before it is not a number (Model X100),
    number words (see _word_numbers). Returned as floats."""
    out = []
    for sign, intpart, dec, mult in _NUM_RE.findall(s or ""):
        x = float(intpart.replace(",", "") + (dec or ""))
        x *= _MULT.get(mult, 1)
        out.append(-x if sign else x)
    return out + _word_numbers(s)


# unit -> (dimension, factor to the base unit). Units outside this list are not read (declared).
UNITS = {}
for _names, _dim, _f in [
        (("km", "kilometre", "kilometres", "kilometer", "kilometers"), "length", 1000.0),
        (("mi", "mile", "miles"), "length", 1609.344), (("m", "metre", "metres", "meter", "meters"), "length", 1.0),
        (("cm", "centimetre", "centimetres", "centimeter", "centimeters"), "length", 0.01),
        (("mm", "millimetre", "millimetres", "millimeter", "millimeters"), "length", 0.001),
        (("ft", "foot", "feet"), "length", 0.3048), (("inch", "inches"), "length", 0.0254),
        (("yd", "yard", "yards"), "length", 0.9144),
        (("kg", "kilogram", "kilograms"), "mass", 1.0), (("lb", "lbs", "pound", "pounds"), "mass", 0.45359237),
        (("t", "tonne", "tonnes", "ton", "tons"), "mass", 1000.0),
        (("acre", "acres"), "area", 4046.8564224), (("ha", "hectare", "hectares"), "area", 10000.0),
        (("sq km", "km2", "square kilometres", "square kilometers"), "area", 1e6),
        (("second", "seconds", "sec", "s"), "time", 1.0), (("minute", "minutes", "min"), "time", 60.0),
        (("hour", "hours", "h"), "time", 3600.0), (("day", "days"), "time", 86400.0),
        (("week", "weeks"), "time", 604800.0), (("year", "years"), "time_years", 1.0),
        (("%", "percent"), "percent", 1.0), (("mph",), "speed", 0.44704), (("kmh",), "speed", 1 / 3.6),
        (("$", "usd", "dollar", "dollars"), "usd", 1.0), (("€", "eur", "euro", "euros"), "eur", 1.0),
        (("£", "gbp"), "gbp", 1.0)]:
    for _u in _names:
        UNITS[_u] = (_dim, _f)


def units(s):
    """Measurement units written in a value: {(unit, dimension, factor)}."""
    t = " " + (s or "").lower().replace("km/h", " kmh ").replace("per cent", " percent ") + " "
    t = re.sub(r"square kilomet(re|er)s", " km2 ", t).replace("sq km", " km2 ")
    found = set()
    for w in re.findall(r"[a-z]+\d?|[%$€£]", t):
        if w in UNITS:
            found.add((w,) + UNITS[w])
    return found


def _dims(s):
    return {(d, f) for _, d, f in units(s)}


def full_date_strict(s):
    """(day, month, year): 'D Month YYYY', 'Month D, YYYY' or ISO 'YYYY-MM-DD' (the first one in s)."""
    d = all_full_dates(s)
    return d[0] if d else None


def all_full_dates(s):
    """Every full date in s, in any of the three written forms."""
    t = _n(s)
    out = [(int(a), b, int(c)) for a, b, c in re.findall(r"\b(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{3,4})\b", t)]
    out += [(int(b), a, int(c)) for a, b, c in re.findall(r"\b(" + "|".join(MONTHS) + r") (\d{1,2}) (\d{3,4})\b", t)]
    for y, mo, d in re.findall(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", s or ""):
        if 1 <= int(mo) <= 12:
            out.append((int(d), MONTHS[int(mo) - 1], int(y)))
    return out


def _years(ns):
    return [n for n in ns if 1000 <= n <= 2100 and n == int(n)]


_MON_ALT = "|".join(MONTHS)


def strip_dates(s):
    """s without its full dates (any of the three forms): what is left must hold no other number."""
    s = re.sub(r"\b\d{4}-\d{1,2}-\d{1,2}\b", " ", s or "")
    s = re.sub(rf"\b\d{{1,2}}\s+({_MON_ALT})\s*,?\s*\d{{3,4}}\b", " ", s, flags=re.I)
    return re.sub(rf"\b({_MON_ALT})\s+\d{{1,2}}\s*,?\s*\d{{3,4}}\b", " ", s, flags=re.I)


def value_match_strict(pred, gold):
    """05b: values are dates or numbers, scored by rule only (True/False, never uncertain).
    Checked first: a negation not in the reference, a malformed number, or two different full dates -> wrong.
    - two full dates must agree in day, month and year, and the value may hold no other number;
    - a full date against a less detailed reference (year, or month and year): same year, a month in the
      reference must be the date's month, no other number;
    - a less detailed value against a full date: its numbers must be the date's day or year, the year must be
      there, and a month written must be the date's month;
    - otherwise: a month written must be the reference month; units of different dimensions or different
      units are wrong (5 miles vs 5 km; 5 seconds vs 5 minutes); every number written must be a reference
      number (sign and decimals count) and the key number (the largest: the year of a date, or the count)
      must be there. A value with no number is wrong."""
    if not pred or not str(pred).strip():
        return False
    if NEG.search(_n(pred)) and not NEG.search(_n(gold)):
        return False
    if malformed_number(pred):
        return False
    dps, dg = set(all_full_dates(pred)), full_date_strict(gold)
    if len(dps) > 1:
        return False  # two different dates: the value is not one value
    dp = next(iter(dps)) if dps else None
    mp, mg = months(pred), months(gold)
    gn, pn = nums_strict(gold), nums_strict(pred)
    if dp and nums_strict(strip_dates(pred)):
        return False  # a full date followed by another number (12 March 1950 1960)
    if dp and dg:
        return dp == dg
    if dp:  # the reference is less detailed
        if mg and dp[1] not in mg:
            return False
        gy = _years(gn)
        return bool(gy) and dp[2] == max(gy)
    if dg:  # the value is less detailed than the reference date
        if mp and mp != {dg[1]}:
            return False
        return bool(pn) and set(pn) <= {float(dg[0]), float(dg[2])} and float(dg[2]) in pn
    if mp and mg and mp != mg:
        return False
    up, ug = {u[1:] for u in units(pred)}, {u[1:] for u in units(gold)}
    if up and ug and not (up & ug):
        return False
    if not gn or not pn:
        return False
    if mp and not mg:
        # the reference gives only a year: a value with a month is right if its year is the reference year
        ys = _years(pn)
        return bool(ys) and max(gn) in ys and set(pn) <= set(ys)
    return set(pn) <= set(gn) and max(gn) in pn


def single_quantity(v):
    """A 05b value holds ONE date or ONE number: a full date (no other number), a month and a year, a year,
    or exactly one number. Ranges ('1983 to 2016') and lists are not single quantities."""
    if malformed_number(v):
        return False
    ds = set(all_full_dates(v))
    if ds:
        return len(ds) == 1 and not nums_strict(strip_dates(v))
    ns = nums_strict(v)
    return len(ns) == 1


def month_year(v):
    """(month, year) if v is a month and a year with no day ('May 1932'), else None."""
    if full_date_strict(v):
        return None
    m = re.search(rf"\b({_MON_ALT})\s*,?\s*(\d{{4}})\b", _n(v))
    return (m.group(1), int(m.group(2))) if m else None


def month_years(sentence):
    """Every (month, year) written together in the sentence: in full dates and in 'Month YYYY'."""
    out = {(m, y) for _, m, y in all_full_dates(sentence)}
    out |= {(m, int(y)) for m, y in re.findall(rf"\b({_MON_ALT})\s*,?\s*(\d{{4}})\b", _n(sentence))}
    return out


def value_in_sentence(v, sentence):
    """The reference value is written in its supporting sentence, keeping sign, scale, month and unit:
    a full date must be a date of the sentence; otherwise every number of the value must be a number of the
    sentence, every month of the value a month of the sentence, every unit of the value a unit of the sentence."""
    d = full_date_strict(v)
    if d:
        return d in set(all_full_dates(sentence))
    my = month_year(v)
    if my:  # audit round 3: month and year must be ONE expression of the sentence (not the month of another date)
        return my in month_years(sentence)
    ns, sn = nums_strict(v), set(nums_strict(sentence))
    if not ns or not set(ns) <= sn:
        return False
    if not months(v) <= months(sentence):
        return False
    return {u[1:] for u in units(v)} <= {u[1:] for u in units(sentence)}


def parse_final_strict(final):
    """'<verdict>; <name>: <value>; <name>: <value>' -> (verdict, [(name, value), (name, value)]), else None.
    Exactly three parts; each pair split at its last colon; the verdict must not itself look like a pair."""
    parts = [p.strip() for p in (final or "").split(";")]
    if len(parts) != 3 or not all(parts):
        return None
    verdict = parts[0]
    pairs = []
    for p in parts[1:]:
        if ":" not in p:
            return None
        n, v = (x.strip() for x in p.rsplit(":", 1))
        if not n or not v:
            return None
        pairs.append((n, v))
    if ":" in verdict and nums_strict(verdict.rsplit(":", 1)[1]) and not any(_exact_full(verdict, n) for n, _ in pairs):
        return None  # looks like a 'name: value' pair, unless it is exactly one of the written names (John Wick: Chapter 2)
    return verdict, pairs


def _exact(a, b):
    strip = lambda s: _n(re.sub(r"\([^)]*\)", " ", s or ""))
    return bool(strip(a)) and strip(a) == strip(b)


def _exact_full(a, b):
    """Same name INCLUDING a qualifier in brackets: 'Batman (1989 film)' is not 'Batman (1966 film)'."""
    return bool(_n(a)) and _n(a) == _n(b)


def _name_score(n, e):
    return 3 if _exact_full(n, e) else 2 if _exact(n, e) else 1 if name_match(n, e) else 0


def match_names(names, entities, score_name=None):
    """One-to-one assignment of the written names to the two entities: exact names first, then name_match.
    Returns [index of the written name for entity 0, for entity 1] or None if there is no assignment or two
    equally good ones."""
    best, tie = None, False
    for perm in ((0, 1), (1, 0)):  # perm[i] = written name given to entity i
        sc = 0
        for i in (0, 1):
            x = (score_name or _name_score)(names[perm[i]], entities[i])
            if not x:
                sc = None
                break
            sc += x
        if sc is None:
            continue
        if best is None or sc > best[0]:
            best, tie = (sc, perm), False
        elif sc == best[0]:
            tie = True
    return None if best is None or tie else list(best[1])


def _support_text(task, G, i):
    ctx = {t: s for t, s in task.get("context", [])}
    sup = (G.get("support") or [[], []])[i]
    return " ".join(ctx[t][k] for t, k in sup if t in ctx and k < len(ctx[t]))


def alias_supported(name, task, G, i):
    """Audit round 3: a written name that is not the entity's name counts as that entity only if the QUESTION
    names it ("... or Rob Zombie's band White Zombie?"), or if it is exactly the dataset answer and the entity is the
    winner. Names found only in the supporting sentences (a director, a birth name) are not accepted: the line is
    incomplete_names, in the values and in the verdict alike."""
    w = _n(re.sub(r"\([^)]*\)", " ", name or ""))
    if not w or any(name_match(name, e) for e in G["entities"]):
        return False
    if i == G.get("answer_entity") and _exact(name, task.get("answer", "")):
        return True  # the dataset answer names the winner by definition ("Jorge Leal Amado de Faria" for Jorge Amado)
    return bool(re.search(rf"\b{re.escape(w)}\b", _n(task.get("question", ""))))


NO_WINNER = {"neither", "both", "none", "same", "equal", "tie", "neither of them", "both of them"}


class Comparison05b(Comparison05):
    """05b: only comparisons of dates or numbers; two labelled final lines; rule-only scoring."""
    name = "qa_comparison_05b"
    FINAL_BLOCK = (
        "End with exactly two last lines:\n"
        "ANSWER: <the direct answer to the QUESTION: the name of the thing it asks for, or yes or no if it asks yes or no>\n"
        "VALUES: <first thing compared>: <its date or number>; <second thing compared>: <its date or number>\n"
        "The VALUES are the dates or numbers themselves (for example 12 March 1950, 1987, 8,500), "
        "not words such as older, earlier, more or closer.")
    FINAL_EXAMPLE = "ANSWER: Lyon\nVALUES: Paris: 1801; Lyon: 1795"
    _parse = staticmethod(parse_final_strict)      # 05c overrides (a "no winner" verdict may carry an explanation)
    _score_name = staticmethod(_name_score)        # 05c overrides (names formed from initials, shortened words)

    @classmethod
    def format_ok(cls, final):
        """Format only (no gold): the grammar of the parser, and each value holds a number."""
        p = cls._parse(final)
        return p is not None and all(nums_strict(v) for _, v in p[1])

    def verdict_ok(self, verdict, task):
        """05b: the verdict names the reference winner. The same association as for the values: exact name
        (with qualifiers) first, then partial match, then an alias named in the question."""
        G = self.gold.get(task["id"])
        if not G or G.get("answer_entity") not in (0, 1) or _n(task["answer"]) in ("yes", "no"):
            return super().verdict_ok(verdict, task)
        if not _n(verdict or "") or NEG.search(_n(verdict)):
            return False
        return self.verdict_entity(verdict, task) == G["answer_entity"]

    def verdict_entity(self, verdict, task):
        """Index of the entity the verdict names, None if neither (or both equally)."""
        G = self.gold.get(task["id"])
        sc = [self._score_name(verdict, e) for e in G["entities"]]
        if max(sc) > 0:
            return sc.index(max(sc)) if sc.count(max(sc)) == 1 else None
        al = [i for i in (0, 1) if alias_supported(verdict, task, G, i)]
        return al[0] if len(al) == 1 else None

    def verdict_kind(self, verdict, task):
        """'entity' (names one of the two things); 'document_name' (a name written in the task's documents or question
        that is neither thing, e.g. a director or a birth name: it cannot be assigned, so the line is incomplete_names,
        exactly as the same name would be in the values, audit round 3); 'other' (anything else: 'Neither', 'They are
        the same age', 'Cannot determine', a number: a wrong answer)."""
        if self.verdict_entity(verdict, task) is not None:
            return "entity"
        v = _n(re.sub(r"\([^)]*\)", " ", verdict or ""))
        if (not re.search(r"[a-z]", v) or v in NO_WINNER or v in ("yes", "no") or len(v) < 4
                or not re.search(r"[A-Z]", verdict or "")):
            return "other"
        text = _n(task.get("question", "") + " " + " ".join(" ".join(x) for _, x in task.get("context", [])))
        return "document_name" if re.search(rf"\b{re.escape(v)}\b", text) else "other"

    def score(self, final, task, scorer=None):
        """Outcomes: no_final; incomplete_form (the line fails format_ok); incomplete_names (a value cannot be
        given to each of the two things); otherwise right or wrong by rule. format_ok and the scoring agree."""
        if final is None or not str(final).strip():
            return {"ok": False, "verdict_ok": False, "values_ok": False, "uncertain": False, "method": "no_final"}
        G = self.gold.get(task["id"])
        if not self.format_ok(final):
            return {"ok": False, "verdict_ok": False, "values_ok": False, "uncertain": False,
                    "method": "incomplete_form", "incomplete": True}
        verdict, pairs = self._parse(final)
        names = [n for n, _ in pairs]
        perm = match_names(names, G["entities"], self._score_name)
        method = "rule_strict"
        if perm is None:
            # one name matches one entity and the other name matches neither: elimination, only for an
            # alias that the task's text supports (audit 05b round 2: "New York Rangers" is not "York City")
            hits = [[i for i in (0, 1) if self._score_name(n, G["entities"][i])] for n in names]
            for k in (0, 1):
                if len(hits[k]) == 1 and not hits[1 - k]:
                    i = hits[k][0]
                    if alias_supported(names[1 - k], task, G, 1 - i):
                        perm = [k, 1 - k] if i == 0 else [1 - k, k]
                        method = "rule_strict_alias"
        vok = self.verdict_ok(verdict, task)
        if perm is None or (_n(task["answer"]) not in ("yes", "no") and self.verdict_kind(verdict, task) == "document_name"):
            # a name that cannot be given to either thing, in the values OR in the verdict (audit round 3)
            return {"ok": False, "verdict_ok": vok, "values_ok": False, "uncertain": False,
                    "method": "incomplete_names", "incomplete": True}
        res = [value_match_strict(pairs[perm[i]][1], G["values"][i]) for i in (0, 1)]
        return {"ok": bool(vok and all(res)), "verdict_ok": vok, "values_ok": all(res), "uncertain": False,
                "method": method, "value_results": res}

    def pairs_by_entity(self, final, task):
        """{entity index: written value} for a line in the grammar (used to compare a retry with the first line)."""
        p = self._parse(final)
        G = self.gold.get(task["id"]) if task else None
        if not p or not G:
            return None
        perm = match_names([n for n, _ in p[1]], G["entities"], self._score_name)
        return None if perm is None else {i: p[1][perm[i]][1] for i in (0, 1)}


# ====================================================================== pre-registration 05c
# Pilot 05b failed on criterion 4: a confusion makes the two values equal, agent 3 answers "Neither" and writes
# an explanation as an extra part, or shortens a name ("4 WTC", "Penn State", "UCSF"). 05c changes only this.
NO_WINNER_START = ("neither", "tie", "same", "both", "none", "simultaneously", "equal")


def is_no_winner(verdict):
    """A verdict that says no thing wins: 'Neither', 'Tie', 'Same year', 'Neither (same day)', 'Both in 1855'."""
    w = re.findall(r"[a-z]+", re.sub(r"\([^)]*\)", " ", verdict or "").lower())  # raw words: 'The Neither Band' is not one
    return bool(w) and w[0] in NO_WINNER_START


def parse_final_05c(final):
    """05b grammar, plus one case: a no-winner verdict may be followed by explanation parts before the two pairs
    ('Neither; they were born on the same day; A: 1948; B: 1948'). The explanation is dropped; the last two parts
    must be valid pairs, and the explanation parts may not contain a colon (a third pair such as 'A: unknown' is never
    dropped). Any other line with more than three parts is still not in the grammar."""
    p = parse_final_strict(final)
    if p is not None:
        return p
    parts = [x.strip() for x in (final or "").split(";")]
    if len(parts) < 4 or not is_no_winner(parts[0]):
        return None
    if any(":" in m for m in parts[1:-2]):
        return None  # audit 05c: a middle part with a colon may be a third pair ('A: unknown'): not an explanation
    return parse_final_strict("; ".join([parts[0]] + parts[-2:]))


_ABBR_STOP = {"of", "the", "and", "at", "in", "for", "de", "la", "le", "a", "an"}


def abbrev_match(written, entity):
    """A shortened name: read in order, each written word is either the same word, the start (4+ letters) of the
    entity's next word, or a block of capitals that are the initials of the entity's next words ('4 WTC' for
    '4 World Trade Center', 'UCSF' for 'University of California, San Francisco', 'Penn State' for 'Pennsylvania
    State University'). It must start at the entity's first word and cover at least two of its words."""
    if "(" in (written or ""):
        return False  # audit 05c: 'RJ (Rachel Jones)' names someone else explicitly; it is not read as a shortened name
    ent = [w for w in _n(re.sub(r"\([^)]*\)", " ", entity or "")).split() if w not in _ABBR_STOP]
    toks = re.findall(r"[A-Za-z0-9]+", written or "")
    if not ent or not toks:
        return False
    k = 0
    for t in toks:
        tl = t.lower()
        if k < len(ent) and tl == ent[k]:
            k += 1
        elif len(t) >= 2 and t.isupper() and t.isalpha() and "".join(w[0] for w in ent[k:k + len(t)]) == tl:
            k += len(t)
        elif k < len(ent) and len(tl) >= 4 and tl.isalpha() and ent[k].startswith(tl):
            k += 1
        else:
            return False
    return k >= 2


def _name_score_05c(n, e):
    return _name_score(n, e) or (1 if abbrev_match(n, e) else 0)


class Comparison05c(Comparison05b):
    """05c: as 05b, with an explicit instruction for the no-winner answer and for the names, the no-winner
    explanation dropped by the parser, and shortened names read."""
    name = "qa_comparison_05c"
    FINAL_BLOCK = Comparison05b.FINAL_BLOCK + (
        "\nIf the two values are equal, write exactly: ANSWER: neither (no explanation on that line)."
        "\nIn VALUES, write each of the two names exactly as it is written in the QUESTION.")
    _parse = staticmethod(parse_final_05c)
    _score_name = staticmethod(_name_score_05c)

    def verdict_entity(self, verdict, task):
        """Audit 05c: a no-winner verdict names no winner, even when it contains a name ('Same as Lyon', 'Both share
        Morgan Llywelyn's date of birth'); otherwise as 05b."""
        if is_no_winner(verdict):
            return None
        return super().verdict_entity(verdict, task)

    def verdict_kind(self, verdict, task):
        """As 05b, but a no-winner verdict ('Same year', 'Neither (same day)') is always an answer (wrong), even
        when its words also occur in the documents."""
        if is_no_winner(verdict):
            return "other"
        return super().verdict_kind(verdict, task)


# ---------------------------------------------------------------- 05b: direction of the comparison (gold check)
_DIR_MIN = r"\b(first|earlier|earliest|older|oldest|before|sooner|fewer|less|least|smaller|smallest|lower|lowest|shorter|shortest)\b"
_DIR_MAX = (r"\b(later|latest|younger|youngest|recent|newer|newest|last|more|most|larger|largest|bigger|biggest|"
            r"higher|highest|greater|greatest|taller|tallest)\b")


def comparison_direction(question, entities=()):
    """'min' if the question asks for the smaller value (born first, older, fewer), 'max' if for the larger
    (younger, more), None if no keyword or keywords of both kinds. The names of the two things are removed
    first, so a title cannot set the direction ('Last Night' in 'released first, Last Night or Sunrise?')."""
    q = " " + _n(question) + " "
    for e in entities:
        en = _n(re.sub(r"\([^)]*\)", " ", e or ""))
        if en:
            q = re.sub(rf"\b{re.escape(en)}\b", " ", q)
    lo, hi = bool(re.search(_DIR_MIN, q)), bool(re.search(_DIR_MAX, q))
    return "min" if lo and not hi else "max" if hi and not lo else None


def _sort_key(v):
    """(key tuple, kind): dates (year, month, day) with None where not given; numbers converted to the base
    unit of their dimension; None if the value cannot be ordered (two units, malformed)."""
    d = full_date_strict(v)
    if d:
        return (d[2], MONTHS.index(d[1]) + 1, d[0]), "date"
    ns = nums_strict(v)
    ys, ms = _years(ns), months(v)
    if ys and ms and len(ms) == 1 and len(ns) == 1:
        return (ys[0], MONTHS.index(next(iter(ms))) + 1, None), "date"
    dims = _dims(v)
    if len(ns) != 1 or len(dims) > 1:
        return None, None
    if dims:
        dim, f = next(iter(dims))
        return (ns[0] * f, None, None), dim
    return (ns[0], None, None), "plain"


def winner_status(question, values, entities=()):
    """(index of the thing the question asks for or None, status). Status: 'ok'; 'no_direction';
    'incomparable' (a value cannot be ordered, or units of different dimensions, or a unit on one side only);
    'tie' (equal at the detail both values give)."""
    # audit round 3: comparability and ties are checked FIRST, whatever the direction (a tie or 2 km vs 3 kg
    # must not pass because the dataset answer's name confirms the winner)
    if len(values) != 2:
        return None, "incomparable"
    (a, ka), (b, kb) = _sort_key(values[0]), _sort_key(values[1])
    if a is None or b is None:
        return None, "incomparable"
    plain_or_date = {"plain", "date"}
    if ka != kb and not (ka in plain_or_date and kb in plain_or_date):
        return None, "incomparable"
    order = None
    for x, y in zip(a, b):
        if x is None or y is None:
            break
        if x != y:
            order = 0 if x < y else 1  # index of the smaller value
            break
    if order is None:
        return None, "tie"
    d = comparison_direction(question, entities)
    if d is None:
        return None, "no_direction"
    return (order if d == "min" else 1 - order), "ok"


def winner_by_values(question, values, entities=()):
    return winner_status(question, values, entities)[0]


def make_family(version, gold=None):
    return {"05a": Comparison05, "05b": Comparison05b, "05c": Comparison05c}[version](gold)
