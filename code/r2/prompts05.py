"""Pre-registration 05 system prompts: three writing levels x declared sources.

All conditions use the same item format (one item per line). REASONING is private: it is
not passed to the next agents and not shown to the judge, so meaning can be lost only in
the items. Role text and inputs are identical across conditions; only the writing rule and
the source rule differ.
"""
import hashlib

WRITING = {
    "normal": "Each item must be understandable on its own: say what each value is.",
    "light": "Keep every item to at most 8 words. Declared sources do not count towards the limit.",
    "strong": ("Keep every item to at most 8 words. Write only the value itself: do not repeat who or "
               "what it refers to. Declared sources do not count towards the limit."),
}
FORMAT = ("Use exactly this format, one item per line, and nothing else:\n"
          "REASONING: <your private reasoning, brief, written before any item; it is NOT passed to the next agents>\n"
          "E1: <item>\nE2: <item>\n...")
PROV = ("Every item must declare where its information comes from, using the ids shown in brackets in "
        "the input (for example M0.E1 or M1.E2). Cite only ids that contain the information you use. "
        "Append to each item: | SOURCE: <ids separated by commas>.")
LEVELS = ("normal", "light", "strong")


def system_prompt05(fam, role, writing, provenance):
    name, task = fam.ROLES[role]
    parts = [f"ROLE: {name}. You are agent {role} of 3 in a chain. {task}", FORMAT, WRITING[writing]]
    if provenance:
        parts.append(PROV)
    if role == 3 and getattr(fam, "FINAL_BLOCK", None):  # 05b: two labelled lines
        fin = fam.FINAL_BLOCK
        if provenance:
            fin += "\nAppend to the ANSWER line: | SOURCE: <ids>."
        parts.append(fin + f"\nExample of the form (not of the content):\n{fam.FINAL_EXAMPLE}"
                     "\nThese two lines are not subject to any word limit.")
    elif role == 3:
        fin = f"End with a last line: FINAL: {fam.FINAL_HINT}"
        if provenance:
            fin += " | SOURCE: <ids>"
        parts.append(fin + "\nExample of the form (not of the content): FINAL: yes; Paris: France; Lyon: France"
                     "\nThe FINAL line is not subject to any word limit.")
    parts.append(f"CONDITION: writing={writing} provenance={int(provenance)}")
    return "\n".join(parts)


def prompts_hash05(fam):
    blob = "\n".join(system_prompt05(fam, r, w, p) for r in (1, 2, 3) for w in LEVELS for p in (0, 1))
    return hashlib.sha256(blob.encode()).hexdigest()[:16]
