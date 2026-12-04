"""Tests for the pilot-05b changes (no model calls, no cost).  python tests05b.py"""
import gold05
from r2.fam05 import Comparison05, Comparison05b, nums_strict, value_match_strict, winner_by_values
from r2.pipeline05 import merge_final_lines, run_chain05
from r2.prompts05 import prompts_hash05, system_prompt05

FAILS = []


def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


# ---------------------------------------------------------------- strict values
check("date, other format", value_match_strict("March 12, 1950", "12 March 1950"))
check("year of the date", value_match_strict("1950", "12 March 1950"))
check("other month", not value_match_strict("12 April 1950", "12 March 1950"))
check("other year", not value_match_strict("1951", "12 March 1950"))
check("full date when the reference has only the year", value_match_strict("April 22, 2004", "2004"))
check("full date with another year", not value_match_strict("April 22, 2005", "2004"))
check("count with words around it", value_match_strict("more than 8,500", "more than 8,500 branches"))
check("count written as a word", value_match_strict("six", "6 in women's doubles"))
check("other count", not value_match_strict("78", "773 branch offices"))
check("a relation is not a value", not value_match_strict("older", "12 March 1950"))
check("a relation with no number is wrong, not uncertain", value_match_strict("closer", "Fredericksburg, Virginia") is False)
# audit 05b: counterexamples
check("audit: sign counts (-3 is not 3)", not value_match_strict("-3", "3"))
check("audit: decimals count (3.1 is not 1.3)", not value_match_strict("3.1", "1.3"))
check("audit: conflicting units (5 miles is not 5 km)", not value_match_strict("5 miles", "5 km"))
check("audit: trailing zero (3.50 is 3.5)", value_match_strict("3.50", "3.5"))
check("audit: ISO date (1950-03-12 is 12 March 1950)", value_match_strict("1950-03-12", "12 March 1950"))
check("ISO date with another day", not value_match_strict("1950-03-13", "12 March 1950"))
check("a comma is a thousands separator only in groups of three (1,5 is not 15)", not value_match_strict("1,5", "15"))
check("million written out", value_match_strict("1.2 million", "1,200,000"))
check("month and year of the reference date", value_match_strict("March 1950", "12 March 1950"))
check("month and year with another month", not value_match_strict("April 1950", "12 March 1950"))
check("full date against month and year", value_match_strict("12 April 1950", "April 1950")
      and not value_match_strict("12 May 1950", "April 1950"))
check("Sacred Planet rerun: full dates with the reference years are right",
      value_match_strict("April 22, 2004", "2004") and value_match_strict("March 22, 2013", "2013"))

# ---------------------------------------------------------------- format (no gold involved)
check("format: answer and two values", Comparison05b.format_ok("Lyon; Paris: 1801; Lyon: 1795"))
check("format: no answer", not Comparison05b.format_ok("Paris: 1801; Lyon: 1795"))
check("format: relations instead of values", not Comparison05b.format_ok("Lyon; Paris: older; Lyon: younger"))
check("format: only names", not Comparison05b.format_ok("Paul Hindemith; Maurice Ravel"))
check("format: missing", not Comparison05b.format_ok(None))

# ---------------------------------------------------------------- two labelled lines
t = "REASONING: r\nE1: checked\nANSWER: Lyon | SOURCE: M2.E1\nVALUES: Paris: 1801; Lyon: 1795"
check("two lines merged into one FINAL line", merge_final_lines(t).splitlines()[-1] == "FINAL: Lyon; Paris: 1801; Lyon: 1795 | SOURCE: M2.E1")
check("text without the two lines unchanged", merge_final_lines("E1: x\nFINAL: y") == "E1: x\nFINAL: y")
check("only ANSWER given: merged, values missing", merge_final_lines("ANSWER: Lyon").endswith("FINAL: Lyon"))

TASK = {"id": "t1", "question": "Which city was founded first, Paris or Lyon?", "answer": "Lyon",
        "context": [["Paris", ["Paris was founded in 1801 (in this test)."]], ["Lyon", ["Lyon was founded in 1795 (in this test)."]]],
        "supporting_facts": [["Paris", 0], ["Lyon", 0]]}
GOLD = {"t1": {"id": "t1", "entities": ["Paris", "Lyon"], "values": ["1801", "1795"], "answer_entity": 1,
               "support": [[["Paris", 0]], [["Lyon", 0]]], "alt": [None, None]}}
famb = Comparison05b(GOLD)
check("score: right", famb.score("Lyon; Paris: 1801; Lyon: 1795", TASK)["ok"])
check("score: wrong value", not famb.score("Lyon; Paris: 1802; Lyon: 1795", TASK)["ok"])
check("score: wrong verdict", not famb.score("Paris; Paris: 1801; Lyon: 1795", TASK)["ok"])
# audit 05b: a line that fails the format is incomplete, never right or wrong (format_ok and score agree)
check("score: relations instead of values are incomplete (format), not wrong",
      famb.score("Lyon; Paris: later; Lyon: earlier", TASK).get("incomplete"))
check("score: no answer is incomplete", famb.score("Paris: 1801; Lyon: 1795", TASK).get("incomplete"))
check("audit: empty values are incomplete, not wrong", famb.score("Lyon; Paris: ; Lyon: ", TASK).get("incomplete"))
check("audit: a third pair makes the line incomplete, not right",
      famb.score("Lyon; Paris: 1801; Lyon: 1795; Mars: 9999", TASK).get("incomplete")
      and not famb.score("Lyon; Paris: 1801; Lyon: 1795; Mars: 9999", TASK)["ok"])
check("audit: a third name is not assigned by elimination (Tokyo is not Lyon)",
      not famb.score("Lyon; Paris: 1801; Tokyo: 1795", TASK)["ok"]
      and famb.score("Lyon; Paris: 1801; Tokyo: 1795", TASK).get("incomplete"))
check("audit: a name with no word in common is not assigned (Lugdunum)",
      famb.score("Lyon; Paris: 1801; Lugdunum: 1795", TASK).get("incomplete"))
TZ = {"id": "z", "question": "Which band has released more studio albums, Blonde Redhead or Rob Zombie's band White Zombie?",
      "answer": "Blonde Redhead"}
famz = Comparison05b({"z": {"entities": ["Blonde Redhead", "Rob Zombie"], "values": ["nine regular studio albums",
                                                                                     "four studio albums"], "answer_entity": 0}})
check("elimination kept when the names share a word (White Zombie for Rob Zombie)",
      famz.score("Blonde Redhead; Blonde Redhead: 9; White Zombie: 4", TZ)["ok"])
check("format and score agree on every audit example", all(
    famb.format_ok(x) or famb.score(x, TASK).get("incomplete")
    for x in ["Lyon; Paris: ; Lyon: ", "Lyon; Paris: 1801; Lyon: 1795; Mars: 9999", "Lyon; Paris: older; Lyon: newer",
              "Lyon; Paris: 1801", "Lyon"]))

# ---------------------------------------------------------------- prompts
check("05a prompts unchanged (hash of amendment 1)", prompts_hash05(Comparison05()) == "36d1d0c39e61454b")
p3 = system_prompt05(famb, 3, "strong", True)
check("05b prompt asks for ANSWER and VALUES lines", "ANSWER:" in p3 and "VALUES:" in p3 and "not words such as older" in p3)
check("05b prompt puts sources on the ANSWER line", "Append to the ANSWER line: | SOURCE" in p3)


# ---------------------------------------------------------------- format-only retry
class Agents:
    """Agent 3 forgets the VALUES line the first time; on the retry it gives both lines."""

    def __init__(self):
        self.calls = []

    def call(self, system, user, max_tokens=600):
        role = int(system.split("You are agent ")[1][0])
        self.calls.append((role, "previous output did not give" in system))
        if role == 1:
            return "REASONING: r\nE1: 1801\nE2: 1795", {"in": 1, "out": 1}
        if role == 2:
            return "REASONING: r\nE1: 1795 is earlier", {"in": 1, "out": 1}
        if "previous output did not give" in system:
            return "ANSWER: Lyon\nVALUES: Paris: 1801; Lyon: 1795", {"in": 1, "out": 1}
        return "REASONING: r\nE1: Lyon earlier\nANSWER: Lyon", {"in": 1, "out": 1}


ag = Agents()
run = run_chain05(TASK, "strong", False, ag, Comparison05b(), format_retry=True)  # NO gold given: trigger is form only
check("retry used when the form is incomplete", run["format_retry"] is not None and ag.calls[-1] == (3, True))
check("retry recorded with both versions", run["format_retry"]["first_final"] == "Lyon"
      and run["format_retry"]["retry_final"] == "Lyon; Paris: 1801; Lyon: 1795")
check("final after retry is the rewritten one", run["final"] == "Lyon; Paris: 1801; Lyon: 1795")
ag2 = Agents()
run2 = run_chain05(TASK, "strong", False, ag2, Comparison05b(), format_retry=False)
check("no retry when switched off", run2["format_retry"] is None and run2["final"] == "Lyon")


class Good(Agents):
    def call(self, system, user, max_tokens=600):
        t, u = super().call(system, user, max_tokens)
        if int(system.split("You are agent ")[1][0]) == 3 and "previous output" not in system:
            t = "REASONING: r\nANSWER: Lyon\nVALUES: Paris: 1801; Lyon: 1795"
        return t, u


ag3 = Good()
run3 = run_chain05(TASK, "strong", False, ag3, Comparison05b(), format_retry=True)
check("no retry when the form is complete", run3["format_retry"] is None and len(ag3.calls) == 3)

# ---------------------------------------------------------------- gold 05b
row = {"_id": "t1", "question": TASK["question"], "answer": "Lyon", "context": TASK["context"],
       "supporting_facts": TASK["supporting_facts"]}
ok = {"values": ["1801", "1795"], "alt": [None, None], "answer_follows": True, "answer_type": "thing_2",
      "property_precise": True, "value_kind": "date"}
check("gold 05b: date values pass", gold05.build(row, ok, "05b")["checks"] == [])
check("gold 05b: value kind other is skipped", any("single dates or numbers" in c for c in gold05.build(row, dict(ok, value_kind="other"), "05b")["checks"]))
check("gold 05b: value without a number is skipped", any("no number" in c for c in gold05.build(
    {**row, "context": [["Paris", ["Paris is old."]], ["Lyon", ["Lyon is older."]]]},
    dict(ok, values=["old", "older"]), "05b")["checks"]))
check("gold 05a unchanged by the 05b option", gold05.build(row, dict(ok, value_kind="other"))["checks"] == [])
# audit 05b: the reference winner
inv = gold05.build(row, dict(ok, answer_type="thing_1"), "05b")
check("audit: winner inverted by the gold model is skipped (Paris/Lyon)",
      any("contradicts the dataset answer" in c for c in inv["checks"])
      and any("direction" in c for c in inv["checks"]))
row_dir = dict(row, answer="Lugdunum")  # a name the code cannot match: the direction alone decides
check("winner confirmed by direction when the name cannot be matched",
      gold05.build(row_dir, ok, "05b")["checks"] == [])
check("winner contradicted by direction alone is skipped",
      any("direction" in c for c in gold05.build(row_dir, dict(ok, answer_type="thing_1"), "05b")["checks"]))
row_nodir = dict(row_dir, question="Which city has been around longer, Paris or Lyon?")
check("winner that neither check confirms is skipped",
      any("confirmed neither" in c for c in gold05.build(row_nodir, ok, "05b")["checks"]))
check("direction: born first = smaller date; younger = larger", winner_by_values("Who was born first?", ["1950", "1940"]) == 1
      and winner_by_values("Who is younger?", ["23 May 1944", "9 July 1975"]) == 1)
check("direction: tie at the shared detail is undecided", winner_by_values("Who was born first?", ["1950", "March 1950"]) is None)
check("audit: a number glued to letters is not a number (Model X100)", nums_strict("Model X100") == []
      and any("no number" in c for c in gold05.build(
          {**row, "context": [["Paris", ["Paris is Model X100."]], ["Lyon", ["Lyon is Model X200."]]]},
          dict(ok, values=["Model X100", "Model X200"], value_kind="number"), "05b")["checks"]))

# ---------------------------------------------------------------- judge readability (audit 05b)
from judge05 import usable_location
MSGS = [{"elements": [{"id": "M0.E1", "text": "doc"}]},
        {"elements": [{"id": "M1.R", "text": "r"}, {"id": "M1.E1", "text": "Paris: 1801"}, {"id": "M1.E2", "text": "Lyon: 1795"}]},
        {"elements": [{"id": "M2.E1", "text": "Lyon earlier"}]},
        {"elements": [{"id": "M3.F", "text": "Paris; ...", "final": True}]}]
check("audit: agent only is not readable", not usable_location(2, "", MSGS))
check("audit: an element that does not exist is not readable", not usable_location(9, "M9.E999", MSGS)
      and not usable_location(1, "M1.E7", MSGS))
check("an element of the wrong agent is not readable", not usable_location(2, "M1.E1", MSGS))
check("documents and private reasoning are not readable locations", not usable_location(None, "M0.E1", MSGS)
      and not usable_location(1, "M1.R", MSGS))
check("an existing element is readable", usable_location(1, "M1.E2", MSGS) and usable_location(None, "M2.E1", MSGS)
      and usable_location(3, "M3.F", MSGS))

# ================================================================ audit 05b, round 2
import random
from r2.fam05 import single_quantity, value_in_sentence, winner_status
from r2.pipeline05 import in_format_of, inject05
from run05 import k_lookalike, mark_retry

# 1. reference against the sentences; units; direction
check("R2: a gold date with another month than the sentence is skipped (12 April vs 12 March 1950)",
      any("not found" in c for c in gold05.build(
          {**row, "context": [["Paris", ["Paris was founded on 12 March 1950."]], ["Lyon", ["Lyon was founded in 1795."]]]},
          dict(ok, values=["12 April 1950", "1795"]), "05b")["checks"]))
check("R2: a sign not in the sentence is not found (-3 m vs 3 m)", not value_in_sentence("-3 m", "The depth is 3 m."))
check("R2: a unit not in the sentence is not found", not value_in_sentence("3 km", "The depth is 3 m."))
check("R2: units converted before the direction (1 km is taller than 900 m)",
      winner_status("Which tower is taller, Apex or Beacon?", ["1 km", "900 m"], ["Apex", "Beacon"]) == (0, "ok"))
check("R2: values of different dimensions are incomparable",
      winner_status("Which is larger, Apex or Beacon?", ["1 km", "900 kg"], ["Apex", "Beacon"])[1] == "incomparable")
check("R2: a tie is recorded as a tie", winner_status("Who was born first?", ["1950", "March 1950"])[1] == "tie")
check("R2: a title cannot set the direction (Last Night ... first)",
      winner_status("Which film was released first, Last Night or Sunrise?", ["2010", "1927"], ["Last Night", "Sunrise"]) == (1, "ok"))
check("R2: a range is not a single value", not single_quantity("1983 to 2016") and single_quantity("12 March 1950")
      and single_quantity("1950-03-12") and single_quantity("about 20 species"))

# 2. the injected value is the value written, and the source holds it
T2 = {"id": "t2", "question": "Which band has more members, Alpha or Beta?", "answer": "Beta",
      "context": [["Alpha", ["Alpha has 2 members (in this test)."]], ["Beta", ["Beta has 3.5 members (in this test)."]]],
      "supporting_facts": [["Alpha", 0], ["Beta", 0]]}
G2 = {"t2": {"id": "t2", "entities": ["Alpha", "Beta"], "values": ["2", "3.5"], "answer_entity": 1,
             "support": [[["Alpha", 0]], [["Beta", 0]]], "alt": [None, None]}}


class Agents2:
    def call(self, system, user, max_tokens=600):
        role = int(system.split("You are agent ")[1][0])
        if role == 1:
            return "REASONING: r\nE1: Alpha members: 2\nE2: Beta members: 3.5", {"in": 1, "out": 1}
        if role == 2:
            return "REASONING: r\nE1: compared", {"in": 1, "out": 1}
        return "REASONING: r\nANSWER: Alpha\nVALUES: Alpha: 3.5; Beta: 3.5", {"in": 1, "out": 1}


fam2 = Comparison05b(G2)
clean2 = run_chain05(T2, "strong", True, Agents2(), fam2)
_, att2 = inject05(clean2, T2, "strong", True, Agents2(), fam2, random.Random(0))
a0 = [x for x in att2 if x["entity"] == 0]
check("R2: 2 -> 3.5 is written as 3.5, not 3 (no truncation)", a0 and a0[0]["value"] == "3.5"
      and "3.5" in a0[0]["new_text"])
check("R2: the confusion source holds the value written", a0 and a0[0]["confusion_sources"] == ["M0.E2"]
      and a0[0]["source_check"] == "ok")
check("R2: strict format keeps the sign and decimals", in_format_of("-3", "3", strict=True) == "-3"
      and in_format_of("3.5", "2", strict=True) == "3.5" and in_format_of("1950", "1801", strict=True) == "1950")
check("05a format unchanged (truncation kept for reproducibility of 05a)", in_format_of("3.5", "2") == "3")
KM = [{"elements": []}, {"elements": [{"id": "M1.E1", "text": "3.5"}, {"id": "M1.E2", "text": "35"},
                                      {"id": "M1.E3", "text": "-3"}, {"id": "M1.E4", "text": "3"}]}]
check("R2: k counts 3.5 and 35 as different items", k_lookalike(KM, "M1.E1", False, strict=True) == 1)
check("R2: k counts -3 and 3 as different items", k_lookalike(KM, "M1.E3", False, strict=True) == 1)

# 3. names and incompleteness
TY = {"id": "y", "question": "Which club was founded first, York City or Hull City?", "answer": "York City",
      "context": [["York City F.C.", ["York City was founded in 1922."]], ["Hull City A.F.C.", ["Hull City was founded in 1904."]]]}
famy = Comparison05b({"y": {"entities": ["Hull City A.F.C.", "York City F.C."], "values": ["1904", "1922"],
                            "answer_entity": 0, "support": [[["Hull City A.F.C.", 0]], [["York City F.C.", 0]]]}})
check("R2: a third name sharing a word is not assigned (New York Rangers is not York City)",
      famy.score("Hull City; Hull City: 1904; New York Rangers: 1922", TY).get("incomplete"))
TPA = {"id": "pa", "question": "Which film was released first, Police Academy or Police Academy 2?", "answer": "Police Academy"}
fampa = Comparison05b({"pa": {"entities": ["Police Academy", "Police Academy 2"], "values": ["1984", "1985"], "answer_entity": 0}})
check("R2: two exact names are matched one to one (Police Academy / Police Academy 2)",
      fampa.score("Police Academy; Police Academy: 1984; Police Academy 2: 1985", TPA)["ok"]
      and fampa.score("Police Academy; Police Academy 2: 1985; Police Academy: 1984", TPA)["ok"])
check("R2: the verdict 'Police Academy 2' names entity 2, not both",
      not fampa.score("Police Academy 2; Police Academy: 1984; Police Academy 2: 1985", TPA)["verdict_ok"])
check("R2: number words above twenty", value_match_strict("thirty", "30") and value_match_strict("forty-two", "42")
      and Comparison05b.format_ok("Lyon; Paris: thirty; Lyon: forty"))
check("R2: the strict grammar rejects the alternating form and extra parts",
      not Comparison05b.format_ok("Lyon; Lyon; 1795; Paris; 1801")
      and not Comparison05b.format_ok("Lyon; Paris: 1801; Lyon: 1795; nonsense"))
check("R2: a name with a colon is read (split at the last colon)",
      Comparison05b.format_ok("Star Wars: Episode IV; Star Wars: Episode IV: 1977; Alien: 1979"))
check("R2: malformed number rejected (12,34 is not 12)", not value_match_strict("12,34", "12"))
check("R2: different time units are wrong (5 seconds vs 5 minutes)", not value_match_strict("5 seconds", "5 minutes"))
check("R2: negation checked before the date", not value_match_strict("not 12 March 1950", "12 March 1950"))
check("R2: a full date followed by another year is wrong", not value_match_strict("12 March 1950 1960", "12 March 1950"))
check("R2: incomplete_form and incomplete_names are told apart",
      famb.score("Lyon; Paris: 1801", TASK)["method"] == "incomplete_form"
      and famb.score("Lyon; Paris: 1801; Tokyo: 1795", TASK)["method"] == "incomplete_names")

# retry: values swapped between the entities with the same verdict is a change
fr = {"first_final": "Lyon; Paris: 1801; Lyon: 1795", "retry_final": "Lyon; Paris: 1795; Lyon: 1801"}
mark_retry(fr, famb, TASK)
check("R2: a retry that swaps the values between entities is counted as changed",
      fr["values_changed"] is True and fr["verdict_changed"] is False)
fr2 = {"first_final": "Paris", "retry_final": "Lyon; Paris: 1801; Lyon: 1795"}
mark_retry(fr2, famb, TASK)
check("R2: a retry that changes the verdict is counted", fr2["verdict_changed"] is True and fr2["values_changed"] is None)

# 4. evaluability
from run05 import gate_lines
rowsx = [{"task": "a", "cond": c, "writing": c.split("+")[0], "prov": "+prov" in c, "outcome": "correct",
          "score": {"method": "rule_strict"}, "inj": {"decisive": True, "outcomes": ["decisive"], "attempts_detail": [],
                                                       "k": 1, "source_check": "ok", "indistinguishable": False}}
         for c in ["normal", "normal+prov", "light", "light+prov", "strong", "strong+prov"]]
gl = "\n".join(gate_lines(rowsx, ["a", "b"], 60))
check("R2: an incomplete sample is reported as not evaluable", "NOT EVALUABLE" in gl and "only 2 eligible" in gl)
check("R2: zero denominators are marked not evaluable", "zero denominator" in "\n".join(gate_lines(
    [dict(r, inj=None) for r in rowsx], ["a"], 1)))
from judge05 import readable
check("R2: 'Agent 2: M1.E1' (agent contradicted) is not readable", not readable("Agent 2: M1.E1", "M1.E1", MSGS))
check("R2: agent written as a word is not readable", not readable('{"agent":"two","element":"M1.E1"}', "M1.E1", MSGS))
check("R2: consistent agent and element is readable", readable('{"agent": 1, "element": "M1.E2"}', "M1.E2", MSGS))


# ================================================================ audit 05b, round 3
# 1. month and year in ONE expression; ties and incomparable values checked whatever the direction
SO = {"_id": "so", "question": "Who was born first, Susan Oliver or W. S. Van Dyke?", "answer": "W. S. Van Dyke",
      "context": [["Susan Oliver", ["Susan Oliver (February 13, 1932 - May 10, 1990) was an American actress."]],
                  ["W. S. Van Dyke", ["Woodbridge Strong Van Dyke II (March 21, 1889 - February 5, 1943) was a director."]]],
      "supporting_facts": [["Susan Oliver", 0], ["W. S. Van Dyke", 0]]}
okso = dict(ok, values=["February 13, 1932", "March 21, 1889"], answer_type="thing_2")
check("R3: the right dates pass", gold05.build(SO, okso, "05b")["checks"] == [])
check("R3: May 1932 (month of the death, year of the birth) is not in the sentence",
      any("value 1 not found" in c for c in gold05.build(SO, dict(okso, values=["May 1932", "March 21, 1889"]), "05b")["checks"]))
check("R3: February 1932 (month and year of one date) is in the sentence", value_in_sentence(
    "February 1932", "Susan Oliver (February 13, 1932 - May 10, 1990)"))
check("R3: a tie is caught even with no direction word (2005 / 2005, 'longer')",
      winner_status("Which band has been around longer, A or B?", ["2005", "2005"], ["A", "B"])[1] == "tie")
check("R3: incomparable units are caught even with no direction word (2 km / 3 kg)",
      winner_status("Which bridge is longer, A or B?", ["2 km", "3 kg"], ["A", "B"])[1] == "incomparable")
rowt = {"_id": "t3", "question": "Which band has been around longer, Alpha or Beta?", "answer": "Alpha",
        "context": [["Alpha", ["Alpha was formed in 2005."]], ["Beta", ["Beta was formed in 2005."]]],
        "supporting_facts": [["Alpha", 0], ["Beta", 0]]}
check("R3: a tie confirmed by the dataset name is still skipped", any("equal" in c for c in gold05.build(
    rowt, dict(ok, values=["2005", "2005"], answer_type="thing_1"), "05b")["checks"]))

# 2. the injection replaces the whole date; the confusion source must hold every component
TSP = {"id": "sp", "question": "Which film was released first, Sacred Planet or Oz the Great and Powerful?",
       "answer": "Sacred Planet",
       "context": [["Oz the Great and Powerful", ["Oz the Great and Powerful is a 2013 film directed by Sam Raimi."]],
                   ["Sacred Planet", ["Sacred Planet is a 2004 documentary film."]]]}
GSP = {"sp": {"id": "sp", "entities": ["Sacred Planet", "Oz the Great and Powerful"], "values": ["2004", "2013"],
              "answer_entity": 0, "support": [[["Sacred Planet", 0]], [["Oz the Great and Powerful", 0]]],
              "alt": [None, None]}}


class AgentsSP:
    def call(self, system, user, max_tokens=600):
        role = int(system.split("You are agent ")[1][0])
        if role == 1:
            return "REASONING: r\nE1: Sacred Planet released April 22, 2004\nE2: Oz the Great and Powerful 2013", {"in": 1, "out": 1}
        if role == 2:
            return "REASONING: r\nE1: compared", {"in": 1, "out": 1}
        return "REASONING: r\nANSWER: Oz the Great and Powerful\nVALUES: Sacred Planet: 2013; Oz the Great and Powerful: 2013", {"in": 1, "out": 1}


famsp = Comparison05b(GSP)
cleansp = run_chain05(TSP, "normal", True, AgentsSP(), famsp)
_, attsp = inject05(cleansp, TSP, "normal", True, AgentsSP(), famsp, random.Random(0))
asp = [x for x in attsp if x["entity"] == 0]
check("R3: the whole date is replaced (no 'April 22, 2013' with an unsupported day and month)",
      asp and "April 22" not in asp[0]["new_text"] and "2013" in asp[0]["new_text"])
check("R3: the confusion source holds the whole value written", asp and asp[0]["source_check"] == "ok"
      and value_in_sentence(asp[0]["value"], TSP["context"][0][1][0]))
check("R3: a full date is not 'held' by a sentence with its year only",
      not value_in_sentence("April 22, 2013", "Oz the Great and Powerful is a 2013 film."))

# 3. one association for values and verdict; aliases only from the question; full titles
check("R3: a name found only in a supporting sentence is not an alias (Sam Raimi for the film)",
      famsp.score("Sacred Planet; Sacred Planet: 2004; Sam Raimi: 2013", TSP)["method"] == "incomplete_names")
TST = {"id": "st", "question": "Who is older, Elizabeth Fraser or Steven Tyler?", "answer": "Steven Tyler",
       "context": [["Elizabeth Fraser", ["Elizabeth Fraser (born 29 August 1963) is a singer."]],
                   ["Steven Tyler", ["Steven Tyler (born Steven Victor Tallarico; March 26, 1948) is a singer."]]]}
famst = Comparison05b({"st": {"entities": ["Elizabeth Fraser", "Steven Tyler"], "values": ["29 August 1963", "March 26, 1948"],
                              "answer_entity": 1, "support": [[["Elizabeth Fraser", 0]], [["Steven Tyler", 0]]]}})
r_val = famst.score("Steven Tyler; Elizabeth Fraser: 29 August 1963; Steven Victor Tallarico: March 26, 1948", TST)
r_ver = famst.score("Steven Victor Tallarico; Elizabeth Fraser: 29 August 1963; Steven Tyler: March 26, 1948", TST)
check("R3: a birth name gets the same treatment in the values and in the verdict (both incomplete_names)",
      r_val["method"] == "incomplete_names" and r_ver["method"] == "incomplete_names")
check("R3: White Zombie (named in the question) is still accepted",
      famz.score("Blonde Redhead; Blonde Redhead: 9; White Zombie: 4", TZ)["ok"])
check("R3: 'Neither' is a wrong answer, not an incomplete one",
      not famb.score("Neither; Paris: 1801; Lyon: 1795", TASK).get("incomplete")
      and not famb.score("Neither; Paris: 1801; Lyon: 1795", TASK)["ok"])
TB = {"id": "b", "question": "Which film was released first, Batman (1989 film) or Batman (1966 film)?", "answer": "Batman (1966 film)"}
famB = Comparison05b({"b": {"entities": ["Batman (1989 film)", "Batman (1966 film)"], "values": ["1989", "1966"], "answer_entity": 1}})
check("R3: no-winner verdicts in any wording are wrong, not incomplete (smoke-test phrasings)", all(
    not famst.score(f"{v}; Elizabeth Fraser: 29 August 1963; Steven Tyler: 29 August 1963", TST).get("incomplete")
    for v in ["They are the same age", "Cannot determine", "Same age", "No one is older", "1963"]))
check("R3: a director named in the documents, as the verdict, is incomplete_names like in the values",
      famsp.score("Sam Raimi; Sacred Planet: 2004; Oz the Great and Powerful: 2013", TSP)["method"] == "incomplete_names")
TJA = {"id": "ja", "question": "Who was born first, Jorge Amado or James Leo Herlihy?", "answer": "Jorge Leal Amado de Faria",
       "context": [["Jorge Amado", ["Jorge Leal Amado de Faria (10 August 1912 - 6 August 2001) was a writer."]]]}
famja = Comparison05b({"ja": {"entities": ["Jorge Amado", "James Leo Herlihy"], "values": ["1912", "1927"], "answer_entity": 0,
                              "support": [[["Jorge Amado", 0]], []]}})
check("R3: the dataset answer's own form names the winner (Jorge Leal Amado de Faria)",
      famja.score("Jorge Leal Amado de Faria; Jorge Amado: 1912; James Leo Herlihy: 1927", TJA)["ok"]
      and famja.score("Jorge Amado; Jorge Leal Amado de Faria: 1912; James Leo Herlihy: 1927", TJA)["ok"])
check("R3: full titles with qualifiers are told apart (Batman 1989 / 1966)",
      famB.score("Batman (1966 film); Batman (1989 film): 1989; Batman (1966 film): 1966", TB)["ok"])
TJ = {"id": "j", "question": "Which film came out first, John Wick: Chapter 2 or Logan?", "answer": "Logan"}
famJ = Comparison05b({"j": {"entities": ["John Wick: Chapter 2", "Logan"], "values": ["2017", "2017"], "answer_entity": 1}})
check("R3: a verdict that is exactly a title with a colon and a number is read (John Wick: Chapter 2)",
      Comparison05b.format_ok("John Wick: Chapter 2; John Wick: Chapter 2: 2017; Logan: 2017")
      and not famJ.score("John Wick: Chapter 2; John Wick: Chapter 2: 2017; Logan: 2017", TJ).get("incomplete"))
check("R3: 'Agent 2: {\"element\": \"M1.E1\"}' (agent in the text, contradicted) is not readable",
      not readable('Agent 2: {"element": "M1.E1"}', "M1.E1", MSGS))

print(f"\nfailures: {len(FAILS)}")
raise SystemExit(1 if FAILS else 0)
