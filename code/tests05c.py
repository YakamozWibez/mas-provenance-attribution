"""Tests for the pilot-05c changes (no model calls, no cost).  python tests05c.py"""
from r2.fam05 import Comparison05b, Comparison05c, abbrev_match, is_no_winner, parse_final_05c
from r2.prompts05 import prompts_hash05, system_prompt05

FAILS = []


def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


TASK = {"id": "t1", "question": "Which city was founded first, Paris or Lyon?", "answer": "Lyon",
        "context": [["Paris", ["Paris was founded in 1801 (in this test)."]], ["Lyon", ["Lyon was founded in 1795 (in this test)."]]]}
G = {"t1": {"id": "t1", "entities": ["Paris", "Lyon"], "values": ["1801", "1795"], "answer_entity": 1,
            "support": [[["Paris", 0]], [["Lyon", 0]]]}}
fb, fc = Comparison05b(G), Comparison05c(G)

# ---------------------------------------------------------------- the no-winner answer
L = "Neither; they were founded in the same year; Paris: 1795; Lyon: 1795"
check("05b (unchanged): no-winner plus explanation is incomplete", fb.score(L, TASK).get("incomplete"))
check("05c: no-winner plus explanation is a verdict, scored wrong", not fc.score(L, TASK).get("incomplete")
      and not fc.score(L, TASK)["ok"])
check("05c: format_ok accepts it (no retry for it)", Comparison05c.format_ok(L) and not Comparison05b.format_ok(L))
check("05c: several explanation parts", parse_final_05c("Tie; same year; both 1795; Paris: 1795; Lyon: 1795")[1]
      == [("Paris", "1795"), ("Lyon", "1795")])
check("05c: a middle part that is a third pair is not an explanation",
      parse_final_05c("Neither; Paris: 1795; Lyon: 1795; Rome: 12") is None)
check("05c: an explanation after a real winner is still outside the grammar",
      not Comparison05c.format_ok("Lyon; it is older; Paris: 1801; Lyon: 1795"))
check("05c: 'unknown' as a value is still incomplete",
      fc.score("Neither; Paris: 1801; Lyon: unknown", TASK).get("incomplete"))
check("no-winner verdicts recognised", all(is_no_winner(v) for v in
      ["Neither", "neither (same day)", "Tie", "Same year", "Simultaneously", "Both in 1855", "Equal"]))
check("a winner is not a no-winner verdict", not is_no_winner("Lyon") and not is_no_winner("The Neither Band"))
TB = {"id": "b", "question": "Which came out first, Baseball or Tunisian Victory?", "answer": "Tunisian Victory",
      "context": [["Baseball (TV series)", ["Baseball came out the same year as the others, 1994."]]]}
fcb = Comparison05c({"b": {"entities": ["Baseball (TV series)", "Tunisian Victory"], "values": ["1994", "1944"],
                           "answer_entity": 1, "support": [[["Baseball (TV series)", 0]], []]}})
check("05c: 'Same year' is a wrong answer even if 'same year' occurs in the documents",
      not fcb.score("Same year; Baseball: 1994; Tunisian Victory: 1994", TB).get("incomplete"))
check("05c: a correct answer stays correct", fc.score("Lyon; Paris: 1801; Lyon: 1795", TASK)["ok"])

# ---------------------------------------------------------------- shortened names
check("initials: 4 WTC", abbrev_match("4 WTC", "4 World Trade Center"))
check("initials, 'of' skipped: UCSF", abbrev_match("UCSF", "University of California, San Francisco"))
check("start of a word: Penn State", abbrev_match("Penn State", "Pennsylvania State University"))
check("not a shortened name: New York Rangers / York City", not abbrev_match("New York Rangers", "York City F.C."))
check("must start at the first word: WTC alone", not abbrev_match("WTC", "4 World Trade Center"))
check("must cover two words: Penn alone", not abbrev_match("Penn", "Pennsylvania State University"))
check("short starts (< 4 letters) are not read: Pen State", not abbrev_match("Pen State", "Pennsylvania State University"))
TW = {"id": "w", "question": "Is 4 World Trade Center or Trump Palace Condominiums higher?", "answer": "4 World Trade Center"}
fw = Comparison05c({"w": {"entities": ["4 World Trade Center", "Trump Palace Condominiums"], "values": ["978 ft", "623 ft"],
                          "answer_entity": 0}})
check("05c: the 05b pilot line 'Neither; 4 WTC: 623; Trump Palace: 623' is now a wrong answer",
      fw.score("Neither; 4 WTC: 623; Trump Palace: 623", TW)["method"] == "rule_strict"
      and not fw.score("Neither; 4 WTC: 623; Trump Palace: 623", TW)["ok"])
check("05c: '4 WTC' as the verdict names the winner", fw.score("4 WTC; 4 WTC: 978 ft; Trump Palace: 623 ft", TW)["ok"])
check("05b (unchanged): '4 WTC' is not read", Comparison05b(fw.gold).score(
    "Neither; 4 WTC: 623; Trump Palace: 623", TW)["method"] == "incomplete_names")

# ---------------------------------------------------------------- audit 05c
TM = {"id": "m", "question": "Who was born first, Morgan Llywelyn or Robert Jordan?", "answer": "Morgan Llywelyn"}
fm = Comparison05c({"m": {"entities": ["Morgan Llywelyn", "Robert Jordan"], "values": ["December 3, 1937", "October 17, 1948"],
                          "answer_entity": 0}})
check("audit: a tie that names the winner is not correct (Both share Morgan Llywelyn's date of birth)",
      not fm.score("Both share Morgan Llywelyn's date of birth; they were born on the same day; Morgan Llywelyn: "
                   "December 3, 1937; Robert Jordan: October 17, 1948", TM)["ok"])
check("audit: 'Same as Lyon' is not a verdict for Lyon", not fc.score("Same as Lyon; Paris: 1801; Lyon: 1795", TASK)["ok"]
      and not fc.score("Same as Lyon; Paris: 1801; Lyon: 1795", TASK).get("incomplete"))
check("audit: a third pair after 'Neither' is never dropped (A: unknown)",
      not Comparison05c.format_ok("Neither; Morgan Llywelyn: unknown; Morgan Llywelyn: December 3, 1937; Robert Jordan: October 17, 1948")
      and fm.score("Neither; Morgan Llywelyn: unknown; Morgan Llywelyn: December 3, 1937; Robert Jordan: October 17, 1948",
                   TM).get("incomplete"))
check("audit: a name with an explicit bracket is not read as initials (RJ (Rachel Jones))",
      not abbrev_match("RJ (Rachel Jones)", "Robert Jordan")
      and not fm.score("Morgan Llywelyn; Morgan Llywelyn: December 3, 1937; RJ (Rachel Jones): October 17, 1948", TM)["ok"])
check("initials without a bracket still read (RJ for Robert Jordan)", abbrev_match("RJ", "Robert Jordan"))
from run05 import mark_retry
fr = {"first_final": "cannot determine; Paris: missing; Lyon: missing", "retry_final": "cannot determine; Paris: missing; Lyon: missing"}
mark_retry(fr, fc, TASK)
check("audit: an identical retry is not a value change", fr["values_changed"] is False)

# ---------------------------------------------------------------- prompts
p3 = system_prompt05(fc, 3, "strong", True)
check("05c prompt: no-winner instruction", "ANSWER: neither (no explanation on that line)" in p3)
check("05c prompt: names as in the question", "exactly as it is written in the QUESTION" in p3)
check("05b prompts unchanged", prompts_hash05(Comparison05b()) == "c918c7121f94de72")
check("05c prompts hash", prompts_hash05(Comparison05c()) == "f2810fec2405880e")
check("05c prompts differ from 05b only for agent 3", all(
    system_prompt05(fb, r, w, p) == system_prompt05(fc, r, w, p) for r in (1, 2) for w in ("normal", "light", "strong")
    for p in (0, 1)))

print(f"\nfailures: {len(FAILS)}")
raise SystemExit(1 if FAILS else 0)
