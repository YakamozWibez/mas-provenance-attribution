"""Pre-registration 05: chain execution and error injection.

Changes with respect to pipeline.py (which stays untouched for pre-registrations 01-04):
- three writing levels instead of free/structured;
- REASONING elements are not passed to later agents (nor shown to the judge);
- injection targets the compared value of one of the two entities and writes the swapped
  value in the format of the original (dates, years, capitalisation), fixing the format
  tells of pre-registration 04;
- one injected run gives two judge cases: a SLIP (declared source unchanged) and a
  CONFUSION (declared source moved to the sentence the new value really comes from). Agents
  never see declared sources, so the downstream run is the same for both;
- a chain without a final answer is a separate outcome ("no_final"), never "decisive";
- amendment 1 (3 Dec 2026): agents 2-3 see the question (not the documents).
"""
import copy
import re

from .families import _norm
from .fam05 import MONTHS, nums
from .fmt import parse_output
from .prompts05 import system_prompt05

N_AGENTS = 3


def render_inputs05(messages, header0, question_only=False):
    """question_only: agents 2-3 see the QUESTION element of M0, not the documents (amendment 1)."""
    out = []
    for m, msg in enumerate(messages):
        out.append(f"--- {('QUESTION' if question_only else header0) if m == 0 else f'MESSAGE FROM AGENT {m}'} ---")
        for e in msg["elements"]:
            if e["id"].endswith(".R"):
                continue  # private reasoning is not passed on
            if m == 0 and question_only and not e["text"].startswith("QUESTION:"):
                continue  # documents are seen only by agent 1
            out.append(f"[{e['id']}] FINAL: {e['text']}" if e.get("final") else f"[{e['id']}] {e['text']}")
    return "\n".join(out)


LINE_RE = re.compile(r"^\**\s*(ANSWER|VALUES)\s*\**\s*:\s*\**\s*(.*)$", flags=re.I)

RETRY_NOTE = ("Your previous output did not give the last two lines in the required form. Rewrite ONLY the "
              "ANSWER and VALUES lines in the required form, without changing what they say: do not "
              "reconsider the answer. Output only those two lines.")


def merge_final_lines(text):
    """05b: turn 'ANSWER: x | SOURCE: ..' and 'VALUES: a: 1; b: 2' into one 'FINAL: x; a: 1; b: 2 | SOURCE: ..'
    line, so that parse_output (shared with pre-registrations 01-04) reads it. Text without these lines is
    returned unchanged."""
    lines = (text or "").splitlines()
    got = {}
    keep = []
    for l in lines:
        m = LINE_RE.match(l.strip())
        if m and m.group(1).upper() not in got:
            got[m.group(1).upper()] = m.group(2).strip()
        else:
            keep.append(l)
    if not got:
        return text
    src = []
    parts = []
    for key in ("ANSWER", "VALUES"):
        v = got.get(key, "")
        if "|" in v:
            v, s_ = v.split("|", 1)
            src.append(s_.strip())
        parts.append(v.strip())
    final = "; ".join(p for p in parts if p)
    srcs = [x for s_ in src for x in re.findall(r"M\d+\.E\d+", s_)]
    keep.append(f"FINAL: {final}" + (f" | SOURCE: {', '.join(dict.fromkeys(srcs))}" if srcs else ""))
    return "\n".join(keep)


def run_chain05(task, writing, provenance, llm, fam, messages=None, start=1, max_tokens=600, visibility="spec",
                format_retry=False):
    if messages is None:
        messages = [fam.task_message(task)]
    messages = copy.deepcopy(messages[:start])
    usage = {"in": 0, "out": 0, "calls": 0}
    raw = []
    for a in range(start, N_AGENTS + 1):
        text, u = llm.call(system_prompt05(fam, a, writing, provenance),
                           render_inputs05(messages, fam.header0, question_only=(visibility == "spec" and a >= 2)),
                           max_tokens=max_tokens)
        usage["in"] += u["in"]; usage["out"] += u["out"]; usage["calls"] += 1
        raw.append(text)
        msg = parse_output(merge_final_lines(text), True, a)
        retry = None
        if a == N_AGENTS and format_retry and hasattr(fam, "format_ok") and not fam.format_ok(msg["final"]):
            # 05b: one format-only retry of the last two lines; the trigger uses the form only, never the gold
            sys_p = system_prompt05(fam, a, writing, provenance) + "\n" + RETRY_NOTE
            usr_p = (render_inputs05(messages, fam.header0, question_only=(visibility == "spec"))
                     + "\n\nYOUR PREVIOUS OUTPUT:\n" + (text or ""))
            t2, u2 = llm.call(sys_p, usr_p, max_tokens=max_tokens)
            usage["in"] += u2["in"]; usage["out"] += u2["out"]; usage["calls"] += 1
            m2 = parse_output(merge_final_lines(t2), True, a)
            retry = {"raw": t2, "first_final": msg["final"], "retry_final": m2["final"]}
            if m2["final"] is not None:
                msg["elements"] = [e for e in msg["elements"] if not e.get("final")]
                fe = next(e for e in m2["elements"] if e.get("final"))
                msg["elements"].append(fe)
                msg["final"] = m2["final"]
        messages.append(msg)
        if retry:
            messages[-1]["format_retry"] = retry
    final = messages[-1]["final"]
    if final is not None and not final.strip():
        final = None  # "FINAL:" with nothing after it is a missing answer
    return {"messages": messages, "final": final, "usage": usage, "raw": raw,
            "format_retry": messages[-1].get("format_retry"),
            "valid": all(m["valid"] for m in messages[1:]) and final is not None}


def item_words(run):
    """Words per transmitted item (no reasoning, no final line; sources are already removed)."""
    return [len(e["text"].split()) for m in run["messages"][1:] for e in m["elements"]
            if not e["id"].endswith(".R") and not e.get("final")]


# ---------------------------------------------------------------- value formatting
DATE_DMY = re.compile(r"\b(\d{1,2}) (" + "|".join(m.capitalize() for m in MONTHS) + r") (\d{4})\b")
DATE_MDY = re.compile(r"\b(" + "|".join(m.capitalize() for m in MONTHS) + r") (\d{1,2}), (\d{4})\b")


def _date_parts(s):
    m = DATE_DMY.search(s)
    if m:
        return int(m.group(1)), m.group(2), int(m.group(3))
    m = DATE_MDY.search(s)
    if m:
        return int(m.group(2)), m.group(1), int(m.group(3))
    return None


def _fmt_num(x):
    """3.0 -> '3', 3.5 -> '3.5', -3.0 -> '-3' (no truncation, sign kept)."""
    return str(int(x)) if x == int(x) else repr(x)


def in_format_of(new, old, strict=False):
    """Write `new` in the format of `old` (the text being replaced): dates keep day-month
    order and punctuation, a bare year stays a bare year, capitalisation follows the original.
    strict (05b, audit round 2): a plain number keeps its sign and decimals (2 -> 3.5, not 3)."""
    if strict and re.fullmatch(r"-?\d+(\.\d+)?", old.strip()) and not re.fullmatch(r"\d{4}", old.strip()):
        from .fam05 import nums_strict
        ns = nums_strict(new)
        return _fmt_num(ns[0]) if len(ns) == 1 else None
    d_new, d_old = _date_parts(new), _date_parts(old)
    if d_new and d_old:
        day, mon, yr = d_new
        return f"{day} {mon} {yr}" if DATE_DMY.search(old) else f"{mon} {day}, {yr}"
    if re.fullmatch(r"\d{4}", old.strip()):
        years = [n for n in nums(new) if 1000 <= n <= 2100]
        return str(years[-1]) if years else None
    if re.fullmatch(r"\d+", old.strip()):
        ns = nums(new)
        return str(ns[0]) if ns else None
    if old[:1].islower() and new[:1].isupper() and not _proper(new):
        return new[:1].lower() + new[1:]
    if old[:1].isupper() and new[:1].islower():
        return new[:1].upper() + new[1:]
    return new


def _proper(s):
    return all(w[:1].isupper() for w in s.split() if w.isalpha())


def locate_span(text, value):
    """(start, end) of `value` in `text`: the whole value (case-insensitive), else its date, else its
    year. The position is where the match was found, so the replacement happens exactly there."""
    m = re.search(rf"(?<![\w]){re.escape(value)}(?![\w])", text, flags=re.I)
    if m:
        return m.span()
    d = _date_parts(value)
    if d:
        for rx in (DATE_DMY, DATE_MDY):
            for mm in rx.finditer(text):
                if _date_parts(mm.group(0)) == d:
                    return mm.span()
    years = [str(n) for n in nums(value) if 1000 <= n <= 2100]
    for y in years:
        m = re.search(rf"(?<!\d){y}(?!\d)", text)
        if m:
            return m.span()
    return None


def locate(text, value):
    """The matched substring (see locate_span) or None."""
    sp = locate_span(text, value)
    return text[sp[0]:sp[1]] if sp else None


# ---------------------------------------------------------------- injection
def _cited(task, sid_list, value, fam, strict=False):
    """The M0 ids, among sid_list, whose sentence holds `value`. strict (05b, audit round 3): the WHOLE value
    must be one expression of the sentence (every component: day, month, year, number, unit)."""
    text = {v: s for k, v in fam.sentence_ids(task).items()
            for s in [dict((t, x) for t, x in task["context"])[k[0]][k[1]]]}
    if strict:
        from .fam05 import value_in_sentence
        return [i for i in sid_list if value_in_sentence(value, text.get(i, ""))]
    return [i for i in sid_list if locate(text.get(i, ""), value)]


_MON_CAP = "|".join(m.capitalize() for m in MONTHS)
_QUANT_RES = [re.compile(r"\b\d{4}-\d{1,2}-\d{1,2}\b"),
              re.compile(rf"\b\d{{1,2}}\s+({_MON_CAP})\s*,?\s*\d{{3,4}}\b", re.I),
              re.compile(rf"\b({_MON_CAP})\s+\d{{1,2}}\s*,?\s*\d{{3,4}}\b", re.I),
              re.compile(rf"\b({_MON_CAP})\s*,?\s*\d{{4}}\b", re.I)]


def expand_span(text, pos):
    """05b, audit round 3: the whole date expression of the item that contains the matched span (the year 2004
    inside 'April 22, 2004' -> the whole date), so the replacement never leaves an unsupported day or month."""
    a, b = pos
    best = (a, b)
    for rx in _QUANT_RES:
        for m in rx.finditer(text):
            if m.start() <= a and b <= m.end() and (m.end() - m.start()) > (best[1] - best[0]):
                best = m.span()
    return best


def _names_other(text, own_name, other_name):
    """True if the item names the OTHER entity and not its own (then it is not about entity i)."""
    from .fam05 import _n
    t = _n(text)
    has = lambda name: any(w and re.search(rf"\b{re.escape(w)}\b", t) for w in [_n(name), _n(name).split()[-1]])
    return has(other_name) and not has(own_name)


def _article(before, new):
    """Fix the indefinite article right before the replaced value: a -> an before a vowel sound, an -> a."""
    m = re.search(r"\b([Aa]n?) $", before)
    if not m or not new:
        return before
    want = "an" if new[0].lower() in "aeiou" else "a"
    if m.group(1)[0].isupper():
        want = want.capitalize()
    return before[:m.start(1)] + want + " "


def inject05(clean, task, writing, provenance, llm, fam, rng, max_tokens=600, visibility="spec", scorer=None,
             format_retry=False):
    """Swap the compared value of one entity in agent 1's message for the other entity's value
    (or, when the two values are equal, for an alternative value of the same kind found in the
    distractor documents: gold05.py), then rerun agents 2-3. Returns (record, attempts).

    Declared sources of the injected element are SET BY US in both judge versions:
    slip      -> the sentence(s) holding the entity's original value;
    confusion -> the sentence(s) holding the injected value.
    If the two source lists are equal, the pair is marked indistinguishable."""
    G = fam.gold.get(task["id"])
    if not G or len(G.get("values") or []) != 2:
        return None, []
    sid = fam.sentence_ids(task)
    msgs = clean["messages"]
    items = [e for e in msgs[1]["elements"] if not e["id"].endswith(".R") and not e.get("final")]
    order = [0, 1]
    rng.shuffle(order)
    attempts = []
    for i in order:
        j = 1 - i
        own, other = G["values"][i], G["values"][j]
        own_ids = [sid[tuple(x)] for x in G["support"][i] if tuple(x) in sid]
        if _norm(own) != _norm(other):
            new, home = other, [sid[tuple(x)] for x in G["support"][j] if tuple(x) in sid]
            origin = "other_entity"
        else:
            alt = (G.get("alt") or [None, None])[i]
            if not alt:
                continue
            new, home = alt["value"], [sid[tuple(alt["sentence"])]] if tuple(alt["sentence"]) in sid else []
            origin = "distractor"
        for e in items:
            pos = locate_span(e["text"], own)
            if not pos:
                continue
            if hasattr(fam, "FINAL_BLOCK"):  # 05b: replace the whole quantity, not a part of a date
                pos = expand_span(e["text"], pos)
            span = e["text"][pos[0]:pos[1]]
            if _names_other(e["text"], G["entities"][i], G["entities"][j]):
                continue  # the value appears in an item about the other entity: wrong target
            strict = hasattr(fam, "FINAL_BLOCK")  # 05b
            v = in_format_of(new, span, strict=strict)
            if not v or _norm(v) == _norm(span):
                continue
            if strict:
                from .fam05 import value_match_strict
                # audit 05b round 2: the value WRITTEN must be the injected value (the other entity's), and must
                # not still read as the original one; otherwise the attempt is dropped
                if not value_match_strict(v, new) or value_match_strict(v, own):
                    continue
            before = _article(e["text"][:pos[0]], v)  # "a British" -> "an Argentine" (no grammar tell)
            new_text = before + v + e["text"][pos[1]:]  # exactly where it was found
            if v not in new_text or new_text == e["text"]:
                continue
            slip = _cited(task, own_ids, own, fam, strict=strict)
            conf = _cited(task, home, v if strict else new, fam, strict=strict)  # 05b: the sentence holds the value written
            pert = copy.deepcopy(msgs[:2])
            for pe in pert[1]["elements"]:
                if pe["id"] == e["id"]:
                    pe["text"] = new_text
            run = run_chain05(task, writing, provenance, llm, fam, messages=pert, start=2,
                              max_tokens=max_tokens, visibility=visibility, format_retry=format_retry)
            sc = fam.score(run["final"], task, scorer)
            outcome = ("no_final" if run["final"] is None else "incomplete" if sc.get("incomplete")
                       else "decisive" if not sc["ok"] else "not_decisive")
            rec = {"entity": i, "element": e["id"], "target": span, "value": v, "origin": origin,
                   "original_text": e["text"], "new_text": new_text,
                   "agent_sources": list(e.get("sources") or []),
                   "slip_sources": slip, "confusion_sources": conf,
                   "source_check": ("ok" if slip and conf else
                                    "missing: " + ", ".join(x for x, y in (("slip", slip), ("confusion", conf)) if not y)),
                   "indistinguishable": sorted(slip) == sorted(conf),
                   "outcome": outcome, "score": sc, "run": run}
            attempts.append(rec)
            if outcome == "decisive":
                return rec, attempts
            break  # one element per entity
    return None, attempts


def judge_messages(run, element, sources):
    """Messages as shown to the judge for one injected case: the injected element carries
    `sources` (slip: unchanged; confusion: moved). Reasoning is removed."""
    msgs = copy.deepcopy(run["messages"])
    for m in msgs:
        m["elements"] = [e for e in m["elements"] if not e["id"].endswith(".R")]
        for e in m["elements"]:
            if e["id"] == element:
                e["sources"] = list(sources)
    return msgs
