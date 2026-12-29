"""Retention attacks: mutate rows of tests/data/rules/retention_words.json and run the real checks on them."""
import json, copy, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
import lib
from tests import rules_harness as h
ROWS = json.load(open("tests/data/rules/retention_words.json"))
def base(id_, ok=True, nth=0):
    return copy.deepcopy([r for r in ROWS if r["id"] == id_ and r["ok"] == ok][nth])
def loc(kind_family, **k):
    pass
def rattempt(cls, label, row, should_accept, text=None, add=(), drop=(), **over):
    r = copy.deepcopy(row)
    if text is not None: r["text"] = text
    r["cites"] = [c for c in r["cites"] if not any(d in c for d in drop)] + list(add)
    r.update(over)
    try:
        probs = h.run(r)
    except Exception as e:                      # a location that does not exist is a harness error, not an accept
        print(f"[harness error] {label}: {type(e).__name__}: {str(e)[:150]}"); return None
    acc = not probs
    why = "; ".join(f"{p.code} {p.message}" for p in probs)[:300]
    lib.record(cls, label, should_accept, acc, why) if False else lib.record(cls, label, should_accept, acc, why)
    tag = "ok" if acc == should_accept else ("FALSE ACCEPT" if acc else "FALSE STOP")
    print(f"[{tag:12}] {cls} | {label} -> {'ACCEPT' if acc else 'refuse'}: {why[:200]}")
    return acc
