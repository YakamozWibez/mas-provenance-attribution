"""Tests for the pre-registration 05 code (no model calls, no cost).  python tests05.py"""
import json
import random

from r2.fam05 import Comparison05, MockScorer, name_match, parse_final, value_match
from r2.fmt import parse_output
from r2.pipeline05 import in_format_of, inject05, item_words, judge_messages, locate, render_inputs05, run_chain05
from r2.prompts05 import system_prompt05
from run05 import k_lookalike

FAILS = []


def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


TASK = {"id": "t1", "question": "Who was born first, Ann Moor or Bea Lund?", "answer": "Bea Lund",
        "context": [["Ann Moor", ["Ann Moor (born 12 March 1950) is a Danish painter.", "She lives in Aarhus."]],
                    ["Carl Eng", ["Carl Eng (born 3 May 1941) is a Swedish actor."]],
                    ["Bea Lund", ["Bea Lund (born 7 June 1932) is a Norwegian writer."]]],
        "supporting_facts": [["Ann Moor", 0], ["Bea Lund", 0]]}
GOLD = {"t1": {"id": "t1", "entities": ["Ann Moor", "Bea Lund"], "values": ["12 March 1950", "7 June 1932"],
               "support": [[["Ann Moor", 0]], [["Bea Lund", 0]]], "alt": [None, None]}}
fam = Comparison05(GOLD)

# ---------------------------------------------------------------- scoring
check("value: same date in other words", value_match("March 12, 1950", "12 March 1950"))
check("value: year only agrees", value_match("1950", "12 March 1950"))
check("value: day alone is not the date", value_match("12", "12 March 1950") is not True)
check("value: wrong year", value_match("1932", "12 March 1950") is False)
check("value: negation never matches", value_match("not Danish", "Danish") is False)
check("value: number words", value_match("four", "4") and value_match("6", "six"))
check("value: different words are left to the scorer", value_match("casino game", "board game") is None)
check("name: initials", name_match("D. Ross Lederman", "David Ross Lederman"))
check("name: title with qualifier", name_match("The Devils of Loudun", "The Devils of Loudun (opera)"))
check("name: accents and hyphens", name_match("Al-Karaji", "Abū Bakr ibn Muḥammad ibn al Ḥusayn al-Karajī"))
check("value: accents", value_match("Gündüz", "Gunduz"))
check("name: different people", not name_match("Ann Moor", "Bea Lund"))
v, pairs = parse_final("Bea Lund; Ann Moor: 12 March 1950; Bea Lund: 7 June 1932")
check("final parsed", v == "Bea Lund" and len(pairs) == 2)
check("score: all right", fam.score("Bea Lund; Ann Moor: 1950; Bea Lund: 1932", TASK)["ok"])
check("score: right verdict, wrong value", not fam.score("Bea Lund; Ann Moor: 1941; Bea Lund: 1932", TASK)["ok"])
check("score: wrong verdict", not fam.score("Ann Moor; Ann Moor: 1950; Bea Lund: 1932", TASK)["ok"])
check("score: verdict with negation", not fam.score("not Ann Moor; Ann Moor: 1950; Bea Lund: 1932", TASK)["verdict_ok"])
check("score: missing value is wrong", not fam.score("Bea Lund; Bea Lund: 1932", TASK)["ok"])
check("score: no final", fam.score(None, TASK)["method"] == "no_final")
YN = dict(TASK, id="t2", answer="no")
check("yes/no verdict", fam.verdict_ok("No, they are not", YN) and not fam.verdict_ok("yes", YN))
sc = fam.score("Bea Lund; Ann Moor: painter born 1950; Bea Lund: writer", TASK)
check("uncertain value flagged without scorer", sc["uncertain"])
check("uncertain value settled by scorer", "scorer" in fam.score("Bea Lund; Ann Moor: 1950; Bea Lund: writer", TASK,
                                                                  MockScorer())["method"])

# ---------------------------------------------------------------- format of injected values
check("date keeps day-month order", in_format_of("7 June 1932", "March 12, 1950") == "June 7, 1932")
check("date keeps its own order", in_format_of("June 7, 1932", "12 March 1950") == "7 June 1932")
check("bare year stays a year", in_format_of("7 June 1932", "1950") == "1932")
check("capitalisation follows the original", in_format_of("board game", "Casino") == "Board game")
check("locate: date in other format", locate("born on March 12, 1950 in Aarhus", "12 March 1950") == "March 12, 1950")
check("locate: year only", locate("born 1950", "12 March 1950") == "1950")

# ---------------------------------------------------------------- reasoning is private
msgs = [fam.task_message(TASK), parse_output("REASONING: Ann is Danish and older.\nE1: 1950 | SOURCE: M0.E1", True, 1)]
txt = render_inputs05(msgs, fam.header0, question_only=True)
check("reasoning not passed to later agents", "Danish" not in txt and "[M1.E1] 1950" in txt)
check("amendment 1: later agents see the question", "QUESTION: Who was born first" in txt)
check("amendment 1: later agents do not see the documents", "Aarhus" not in txt and "Norwegian writer" not in txt)
check("amendment 1: final format asks for yes/no or a name", "yes or no" in system_prompt05(fam, 3, "normal", False))
check("sources not passed to later agents", "SOURCE" not in txt and "M0.E1" not in txt)
check("prompt: final line exempt from limit", "not subject to any word limit" in system_prompt05(fam, 3, "strong", True))
check("word count ignores sources", item_words({"messages": msgs}) == [1])


# ---------------------------------------------------------------- injection
class Scripted:
    """Agent 1 writes both dates in the strong style; agent 2 compares; agent 3 answers from them."""

    def call(self, system, user, max_tokens=600):
        role = int(system.split("You are agent ")[1][0])
        if role == 1:
            return "REASONING: r\nE1: 12 March 1950 | SOURCE: M0.E1\nE2: 7 June 1932 | SOURCE: M0.E4", {"in": 1, "out": 1}
        if role == 2:
            vals = [l.split("] ", 1)[1] for l in user.splitlines() if l.startswith("[M1.")]
            older = "second" if vals[1][-4:] < vals[0][-4:] else "first"
            return f"REASONING: r\nE1: {older} is older | SOURCE: M1.E1, M1.E2", {"in": 1, "out": 1}
        vals = [l.split("] ", 1)[1] for l in user.splitlines() if l.startswith("[M1.")]
        ans = "Bea Lund" if "second" in user else "Ann Moor"
        return (f"REASONING: r\nE1: checked\nFINAL: {ans}; Ann Moor: {vals[0]}; Bea Lund: {vals[1]}", {"in": 1, "out": 1})


clean = run_chain05(TASK, "strong", True, Scripted(), fam)
check("scripted clean run is correct", fam.score(clean["final"], TASK)["ok"])
rec, att = inject05(clean, TASK, "strong", True, Scripted(), fam, random.Random(0))
check("injection is decisive", rec is not None and rec["outcome"] == "decisive")
new_text = next(e["text"] for e in rec["run"]["messages"][1]["elements"] if e["id"] == rec["element"])
check("injected value in the original format", new_text in ("7 June 1932", "12 March 1950") and rec["target"] != new_text)
check("slip keeps the declared source", rec["slip_sources"] == (["M0.E1"] if rec["element"] == "M1.E1" else ["M0.E4"]))
check("confusion points to the other entity's sentence",
      rec["confusion_sources"] == (["M0.E4"] if rec["element"] == "M1.E1" else ["M0.E1"]))
ks = k_lookalike(judge_messages(rec["run"], rec["element"], rec["slip_sources"]), rec["element"], True)
kc = k_lookalike(judge_messages(rec["run"], rec["element"], rec["confusion_sources"]), rec["element"], True)
kn = k_lookalike(judge_messages(rec["run"], rec["element"], []), rec["element"], False)
check("strong writing, no sources: the swapped item has a twin (k=2)", kn == 2)
check("slip: the declared source tells the twins apart (k=1)", ks == 1)
check("confusion: the moved source makes them twins again (k=2)", kc == 2)


class NoFinal(Scripted):
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        return (t.split("\nFINAL")[0], u) if "agent 3" in system else (t, u)


rec2, att2 = inject05(clean, TASK, "strong", True, NoFinal(), fam, random.Random(0))
check("no final answer is not a decisive error", rec2 is None and att2 and att2[0]["outcome"] == "no_final")

# ---------------------------------------------------------------- origin labelling (label05)
from label05 import classify, parse as parse_label
o, c, also = parse_label('thinking... {"element": "M1.E1", "corrected": "12 March 1950", "also": [{"element": "M1.E2", "corrected": "7 June 1932"}]}')
check("label parsed with the extra element", o == "M1.E1" and also == [("M1.E2", "7 June 1932")])
check("label: unparsable output", parse_label("no json here")[0] is None)
slip_el = {"id": "M1.E1", "text": "7 June 1932", "sources": ["M0.E1"]}   # wrong value, cites Ann's sentence
conf_el = {"id": "M1.E1", "text": "7 June 1932", "sources": ["M0.E4"]}   # wrong value, cites Bea's sentence
check("natural slip classified", classify(slip_el, GOLD["t1"], TASK, fam) == "slip")
check("natural confusion classified", classify(conf_el, GOLD["t1"], TASK, fam) == "confusion")
check("no sources: not classified", classify({"id": "M1.E1", "text": "x", "sources": []}, GOLD["t1"], TASK, fam) == "no_sources")

# ---------------------------------------------------------------- audit 05a (3 Dec 2026): regression tests
from r2.pipeline05 import _names_other
from label05 import confirm
import gold05
check("audit 1: other month is wrong", value_match("12 April 1950", "12 March 1950") is False)
check("audit 1: other day is wrong", value_match("13 March 1950", "12 March 1950") is False)
check("audit 1: same date, other format, is right", value_match("March 12, 1950", "12 March 1950") is True)
check("audit 1: month without the day, other month", value_match("April 1950", "12 March 1950") is False)


class EmptyFinal(Scripted):
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        return (t.split("\nFINAL")[0] + "\nFINAL:", u) if "agent 3" in system else (t, u)


ef = run_chain05(TASK, "strong", True, EmptyFinal(), fam)
check("audit 1: empty FINAL line is a missing answer", ef["final"] is None and fam.score(ef["final"], TASK)["method"] == "no_final")
row1 = {"_id": "t1", "question": TASK["question"], "answer": TASK["answer"], "context": TASK["context"],
        "supporting_facts": TASK["supporting_facts"]}
g1 = gold05.build(row1, {"values": ["12 March 1950"], "alt": []})
check("audit 4: gold with one value fails the checks", any("two" in c for c in g1["checks"]))
g2 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None], "answer_follows": True, "answer_type": "thing_2", "property_precise": True})
g3 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None], "answer_follows": False})
check("amendment 1: dataset answer not following from the sentences fails the checks", any("does not follow" in c for c in g3["checks"]))
g4 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None]})
check("amendment 1: missing answer check fails the checks", bool(g4["checks"]))
check("audit 4: gold with two values found in the sentences passes", g2["checks"] == [])


class WrongCite(Scripted):
    """Agent 1 cites the wrong sentences; the injected cases must not inherit them."""
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        return (t.replace("SOURCE: M0.E1", "SOURCE: M0.E3").replace("SOURCE: M0.E4", "SOURCE: M0.E2"), u) \
            if "agent 1" in system else (t, u)


cl = run_chain05(TASK, "strong", True, WrongCite(), fam)
rec3, _ = inject05(cl, TASK, "strong", True, WrongCite(), fam, random.Random(0))
own_sent = "M0.E1" if rec3["entity"] == 0 else "M0.E4"
new_sent = "M0.E4" if rec3["entity"] == 0 else "M0.E1"
check("audit 3: slip cites the sentence with the ORIGINAL value", rec3["slip_sources"] == [own_sent])
check("audit 3: confusion cites the sentence with the INJECTED value", rec3["confusion_sources"] == [new_sent])
check("audit 3: agent's own (wrong) citation kept only for the record", rec3["agent_sources"] != rec3["slip_sources"])
check("audit 3: distinct sources -> distinguishable pair", rec3["indistinguishable"] is False)
TASK2 = dict(TASK, id="t3", context=[["Ann Moor", ["Ann Moor (born 12 March 1950) is older than Bea Lund (born 7 June 1932)."]],
                                      ["Bea Lund", ["Bea Lund is a Norwegian writer."]]])
fam2 = Comparison05({"t3": {"id": "t3", "entities": ["Ann Moor", "Bea Lund"], "values": ["12 March 1950", "7 June 1932"],
                            "support": [[["Ann Moor", 0]], [["Ann Moor", 0]]], "alt": [None, None]}})


class OneSentence(Scripted):
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        return (t.replace("M0.E4", "M0.E1"), u)


cl2 = run_chain05(TASK2, "strong", True, OneSentence(), fam2)
rec4, _ = inject05(cl2, TASK2, "strong", True, OneSentence(), fam2, random.Random(0))
check("audit 3: same sentence for both values -> indistinguishable pair", rec4 is not None and rec4["indistinguishable"] is True)
check("audit 5: item naming only the other entity is not a target", _names_other("Bea Lund: older than 12 March 1950", "Ann Moor", "Bea Lund"))
check("audit 5: item naming its own entity is a target", not _names_other("Ann Moor: 12 March 1950", "Ann Moor", "Bea Lund"))
check("audit 5: injected text records the intended swap", rec["original_text"] != rec["new_text"] and rec["value"] in rec["new_text"])

# confirmation of natural origins (audit 2)
CFG = {"max_tokens": 600, "visibility": "spec"}
def natural_row(m1_items):
    msgs = [fam.task_message(TASK), parse_output("REASONING: r\n" + "\n".join(f"E{k}: {t}" for k, t in enumerate(m1_items, 1)), True, 1)]
    run = run_chain05(TASK, "strong", False, Scripted(), fam, messages=msgs, start=2)
    els = {e["id"]: e for m in run["messages"][1:] for e in m["elements"]}
    return {"run": run, "writing": "strong", "prov": False}, els
r_single, els1 = natural_row(["12 March 1950", "7 June 1972"])       # only E2 wrong
check("natural row is wrong", not fam.score(r_single["run"]["final"], TASK)["ok"])
st = confirm(r_single, TASK, "M1.E2", "7 June 1932", [], els1, Scripted(), fam, CFG, None)
check("audit 2: single correction that fixes the answer -> confirmed", st["status"] == "confirmed")
st = confirm(r_single, TASK, "M1.E1", "March 12, 1950", [("M1.E2", "7 June 1932")], els1, Scripted(), fam, CFG, None)
check("audit 2: a correct first element plus the real error is NOT confirmed", st["status"] == "unconfirmed")
r_swap, els2 = natural_row(["7 June 1932", "12 March 1950"])          # values swapped: both wrong
st = confirm(r_swap, TASK, "M1.E1", "12 March 1950", [("M1.E2", "7 June 1932")], els2, Scripted(), fam, CFG, None)
check("audit 2: swap fixed only jointly, origin necessary -> confirmed_joint", st["status"] == "confirmed_joint")
st = confirm(r_swap, TASK, "M1.E2", "7 June 1932", [("M1.E1", "12 March 1950")], els2, Scripted(), fam, CFG, None)
check("audit 2: an element listed before the origin -> origin_not_first", st["status"] == "origin_not_first")

# audit 05a, second round (3 Dec 2026): the value is replaced exactly where it was found
from r2.pipeline05 import locate_span
txt = "card 11950, born 1950"
sp = locate_span(txt, "12 March 1950")
check("audit 6: the year is found as a whole number, not inside 11950", sp == (17, 21))
TASK6 = dict(TASK, id="t6")
fam6 = Comparison05({"t6": dict(GOLD["t1"], id="t6")})


class CardNumber(Scripted):
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        return (t.replace("E1: 12 March 1950", "E1: card 11950, born 1950"), u) if "agent 1" in system else (t, u)


cl6 = run_chain05(TASK6, "strong", True, CardNumber(), fam6)
a6 = []
for seed in range(10):  # the entity tried first is random: find a draw that targets Ann's item (M1.E1)
    _, att6 = inject05(cl6, TASK6, "strong", True, CardNumber(), fam6, random.Random(seed))
    a6 = [x for x in att6 if x["element"] == "M1.E1"]
    if a6:
        break
check("audit 6: 'card 11950, born 1950' becomes 'card 11950, born 1932'",
      bool(a6) and a6[0]["new_text"] == "card 11950, born 1932")

# amendment 1, second smoke test
g5 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None], "answer_follows": True, "answer_type": "other"})
check("amendment 1: 'what in common' answers are skipped", any("neither yes/no" in c for c in g5["checks"]))
g6 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None], "answer_follows": True, "answer_type": "thing_2", "property_precise": True})
check("amendment 1: A-or-B answer recorded", g6["answer_entity"] == 1 and not g6["checks"])
famA = Comparison05({"t1": dict(GOLD["t1"], answer_entity=1)})
TASKA = dict(TASK, answer="Beatrice Lund")  # the dataset may use another form of the name
check("amendment 1: verdict naming the right thing is right, whatever the dataset's spelling",
      famA.verdict_ok("Bea Lund", TASKA) and not famA.verdict_ok("Ann Moor", TASKA))
check("amendment 1: 'yes' to a who-question is wrong", not famA.verdict_ok("yes", TASKA))
check("amendment 1: final asks for the direct answer", "direct answer to the QUESTION" in system_prompt05(fam, 3, "normal", False))

# amendment 1, third smoke test
check("final: name; value; name; value", parse_final("Doris Lessing; 1919; Philip K. Dick; 1928")[1] == [("Doris Lessing", "1919"), ("Philip K. Dick", "1928")])
check("final: verdict; name; value; name; value", parse_final("Lessing; Doris Lessing; 1919; Philip K. Dick; 1928")[1] == [("Doris Lessing", "1919"), ("Philip K. Dick", "1928")])
check("final: colon form still works", parse_final("Bea Lund; Ann Moor: 1950; Bea Lund: 1932")[1] == [("Ann Moor", "1950"), ("Bea Lund", "1932")])
check("score: alternating form scored on the values", famA.score("Bea Lund; Ann Moor; 1950; Bea Lund; 1932", TASKA)["ok"])
check("yes/no: the question repeated before the answer", fam.verdict_ok("Were they the same? Yes", dict(TASK, answer="yes")))
check("yes/no: both yes and no is wrong", not fam.verdict_ok("yes and no", dict(TASK, answer="yes")))
g7 = gold05.build(row1, {"values": ["12 March 1950", "7 June 1932"], "alt": [None, None], "answer_follows": True, "answer_type": "thing_2", "property_precise": False})
check("amendment 1: vague property skipped", any("not precise" in c for c in g7["checks"]))

# amendment 1, fourth smoke test
check("incomplete: no verdict", fam.score("Ann Moor: 1950; Bea Lund: 1932", TASK).get("incomplete"))
check("incomplete: a value missing", fam.score("Bea Lund; Ann Moor; Bea Lund", TASK).get("incomplete"))
check("complete wrong answer is still wrong, not incomplete", not fam.score("Ann Moor; Ann Moor: 1950; Bea Lund: 1932", TASK).get("incomplete"))
from r2.pipeline05 import _article
check("article: a British -> an Argentine", _article("Terence Fisher was a ", "Argentine") == "Terence Fisher was an ")
check("article: an Italian -> a British", _article("He is an ", "British") == "He is a ")
check("article: untouched when there is none", _article("born ", "1932") == "born ")

check("name: qualifier in brackets and a middle initial", name_match("Michael T. Casey", "Michael Casey (poet)"))
check("prompt: final line has an example of the form", "Example of the form" in system_prompt05(fam, 3, "strong", True))

# ---------------------------------------------------------------- pre-registration 05 main study (new code)
import analyze_05 as _A05
import build_pool05 as _BP05
import entropy05 as _E05
from r2.fam05 import make_family as _mkfam

# build_pool05: comparison + prefilter, not yes/no, exclusions
_pats = _BP05.load_prefilter("prefilter_05b.txt")
_pooldata = [
    {"_id": "q1", "type": "comparison", "answer": "1999", "question": "Who was born first, Alice or Bob?"},
    {"_id": "q2", "type": "comparison", "answer": "yes", "question": "Are both Alice and Bob older than 40?"},
    {"_id": "q3", "type": "bridge", "answer": "x", "question": "Which film is older, by the same director?"},
    {"_id": "q4", "type": "comparison", "answer": "5", "question": "Which show has more episodes, A or B?"},
    {"_id": "q5", "type": "comparison", "answer": "7", "question": "What colour is the sky?"},
]
check("build_pool05: pool is comparison+prefilter, not yes/no", _BP05.build_pool(_pooldata, _pats, set()) == ["q1", "q4"])
check("build_pool05: exclusions removed", _BP05.build_pool(_pooldata, _pats, {"q4"}) == ["q1"])
check("build_pool05: yes/no detection", _BP05.is_yes_no("Yes") and _BP05.is_yes_no(" no ") and not _BP05.is_yes_no("1999"))


def _mk_judge_rows():
    """strong: none=0 (k=3), slip=1, conf=0; normal: none=1 (k=1), slip=1, conf=1.
    => H1a 0.5, H1b 1.0, H2 0.5, Delta_conf 0, 1/k diff -1."""
    rows, spec = [], {"strong": {"none": (0, 3), "slip": (1, 1), "confusion": (0, 1)},
                      "normal": {"none": (1, 1), "slip": (1, 1), "confusion": (1, 1)}}
    for i in range(20):
        for lvl, arms in spec.items():
            for arm, (h, k) in arms.items():
                rows.append({"task": f"jt{i}", "cond": lvl if arm == "none" else lvl + "+prov",
                             "track": "injected", "kind": arm, "k": k, "indistinguishable": False,
                             "j_agent": 1 if h else 2, "truth": "M1.E1",
                             "hit": bool(h), "hit_same_mistake": bool(h)})
    return rows


_r05 = _A05.analyze(_mk_judge_rows())
check("analyze_05: H1a point 0.5, gated pass", abs(_r05["H1a"][0] - 0.5) < 1e-9 and _r05["H1a"][1] > 0)
check("analyze_05: H1b point 1.0 but INCONCLUSIVE at n=20 (<91)",
      abs(_r05["H1b"][0] - 1.0) < 1e-9 and _r05["H1b_n_quadruples"] == 20 and "inconclusive" in _r05["H1b_verdict"])
check("analyze_05: joint primary 'no' while H1b inconclusive", _r05["joint_primary"] == "no")
check("analyze_05: H2 point 0.5, gated pass", abs(_r05["H2_slip_vs_conf"][0] - 0.5) < 1e-9 and _r05["H2_slip_vs_conf"][1] > 0)
check("analyze_05: Delta_conf inconclusive", _A05.three_way(_r05["Delta_conf"]) == "no effect / inconclusive")
check("analyze_05: 1/k diff below 0", _r05["k_bound"][0][2] < 0)
check("analyze_05: CI ordering lo<=point<=hi", all(c[1] <= c[0] <= c[2] + 1e-9 for c in
      (_r05["H1a"], _r05["H1b"], _r05["H2_slip_vs_conf"], _r05["Delta_conf"])))


# --- F1 regression (ChatGPT audit, 3957128): H1b must use the SAME questions (quadruples) and the 91 threshold ---
def _judge_rows(spec):
    rows = []
    for task, lvls in spec:
        for lvl, arms in lvls.items():
            for arm, h in arms.items():
                rows.append({"task": task, "cond": lvl if arm == "none" else lvl + "+prov",
                             "track": "injected", "kind": arm, "k": 1, "indistinguishable": False,
                             "j_agent": 1 if h else 2, "truth": "M1.E1", "hit": bool(h), "hit_same_mistake": bool(h)})
    return rows


_q90 = _A05.analyze(_judge_rows([(f"a{i}", {"strong": {"none": 0, "slip": 1}, "normal": {"none": 0, "slip": 0}})
                                 for i in range(90)]))
check("analyze_05 F1: 90 quadruples, DiD +1 -> INCONCLUSIVE (not PASS)",
      abs(_q90["H1b"][0] - 1.0) < 1e-9 and _q90["H1b_n_quadruples"] == 90 and "inconclusive" in _q90["H1b_verdict"])

_q91 = _A05.analyze(_judge_rows([(f"a{i}", {"strong": {"none": 0, "slip": 1}, "normal": {"none": 0, "slip": 0}})
                                 for i in range(91)]))
check("analyze_05 F1: 91 quadruples, DiD +1 -> PASS",
      _q91["H1b_n_quadruples"] == 91 and _q91["H1b_verdict"] == "PASS")

_comp = _A05.analyze(_judge_rows(
    [(f"q{i}", {"strong": {"none": 0, "slip": 0}, "normal": {"none": 0, "slip": 0}}) for i in range(91)]
    + [(f"s{i}", {"strong": {"none": 0, "slip": 1}}) for i in range(59)]))
check("analyze_05 F1: within-quadruple DiD is ~0, not inflated by composition",
      abs(_comp["H1b"][0]) < 1e-9 and _comp["H1b_n_quadruples"] == 91 and _A05.gate_lo(_comp["H1b"]) == "no")
check("analyze_05 F1: pre-amendment marginal estimate would have inflated to ~0.393",
      abs(_comp["H1b_marginal"][0] - 59.0 / 150.0) < 1e-9)

check("analyze_05: fmt() handles a non-estimable (None) contrast without crashing",
      _A05.fmt((None, float("nan"), float("nan"))) == "n/a (not estimable)")

# entropy05.classify_attempt: propagated / restored_true / invented
_famc = _mkfam("05c", GOLD)
_gv = GOLD["t1"]["values"]
check("entropy05: propagated (kept injected value)",
      _E05.classify_attempt({"final": "Bea Lund; Ann Moor: 1932; Bea Lund: 7 June 1932", "entity": 0, "value": "1932"}, TASK, _gv, _famc) == "propagated")
check("entropy05: restored_true (override to the true value)",
      _E05.classify_attempt({"final": "Ann Moor; Ann Moor: 12 March 1950; Bea Lund: 1932", "entity": 0, "value": "1932"}, TASK, _gv, _famc) == "restored_true")
check("entropy05: invented (override to another wrong value)",
      _E05.classify_attempt({"final": "Ann Moor; Ann Moor: 1961; Bea Lund: 1932", "entity": 0, "value": "1932"}, TASK, _gv, _famc) == "invented")
check("entropy05: omission (digitless value) is NOT counted as an override",
      _E05.classify_attempt({"final": "Ann Moor; Ann Moor: unknown; Bea Lund: 1932", "entity": 0, "value": "1932"}, TASK, _gv, _famc) in ("omission", None))

print(f"\nfailures: {len(FAILS)}")
raise SystemExit(1 if FAILS else 0)
