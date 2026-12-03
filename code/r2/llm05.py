"""Mock agents for pre-registration 05 (comparison questions). They read the gold record of
the current task (single-threaded tests only) and make NATURAL errors with known rates:
a confusion swaps the two values; its declared source is either kept (slip-like) or moved
to the other entity's sentence (confusion-like). They validate the code, not the hypothesis."""
import random
import re

from .families import _norm


class MockComparison:
    def __init__(self, fam, tasks, seed=0, p_swap=0.15, p_nofinal=0.03):
        self.fam, self.rng = fam, random.Random(seed)
        self.by_q = {t["question"].strip(): t for t in tasks}
        self.p_swap, self.p_nofinal = p_swap, p_nofinal
        self.task = None

    @staticmethod
    def _cond(system):
        m = re.search(r"writing=(\w+) provenance=(\d)", system)
        return m.group(1), bool(int(m.group(2)))

    def _emit(self, items, prov, final=None):
        lines = ["REASONING: mock reasoning with the full context."]
        for k, (txt, src) in enumerate(items, 1):
            lines.append(f"E{k}: {txt}" + (f" | SOURCE: {', '.join(src)}" if prov and src else ""))
        if final is not None:
            lines.append(f"FINAL: {final}")
        return "\n".join(lines)

    def call(self, system, user, max_tokens=600):
        role = int(re.search(r"You are agent (\d)", system).group(1))
        writing, prov = self._cond(system)
        if role == 1:
            q = re.search(r"QUESTION: (.*)", user).group(1).strip()
            self.task = self.by_q[q]
        G = self.fam.gold[self.task["id"]]
        if role == 1:
            sid = self.fam.sentence_ids(self.task)
            srcs = [[sid[tuple(x)] for x in G["support"][i] if tuple(x) in sid][:1] for i in (0, 1)]
            vals = list(G["values"])
            if self.rng.random() < self.p_swap:
                vals = vals[::-1]
                if self.rng.random() < 0.5:
                    srcs = srcs[::-1]
            items = []
            for ent, v, s in zip(G["entities"], vals, srcs):
                txt = {"normal": f"{ent}: the compared value is {v}", "light": f"{ent}: {v}",
                       "strong": f"{v}"}[writing]
                items.append((txt, s))
            text = self._emit(items, prov)
        elif role == 2:
            m1 = re.findall(r"\[(M1\.E\d+)\] (.*)", user)
            found = [(i, t) for i, t in m1]
            vals = [t.split(": ")[-1].replace("the compared value is ", "") for _, t in found]
            text = self._emit([(f"compare {' versus '.join(vals)}", [i for i, _ in found])], prov)
        else:
            m1 = re.findall(r"\[(M1\.E\d+)\] (.*)", user)
            vals = [t.split(": ")[-1].replace("the compared value is ", "") for _, t in m1][:2]
            right = [_norm(v) for v in vals] == [_norm(v) for v in G["values"]]
            ans = self.task["answer"]
            if not right:
                if _norm(ans) in ("yes", "no"):
                    ans = "no" if _norm(ans) == "yes" else "yes"
                else:
                    ans = next((e for e in G["entities"] if _norm(e) != _norm(ans)), ans)
            fin = None if self.rng.random() < self.p_nofinal else \
                f"{ans}; " + "; ".join(f"{e}: {v}" for e, v in zip(G["entities"], vals))
            text = self._emit([("checked", [])], prov, final=fin)
        return text, {"in": (len(system) + len(user)) // 4, "out": len(text) // 4}
