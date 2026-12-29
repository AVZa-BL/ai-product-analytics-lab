import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
rows = json.load(open(ROOT + "/tests/data/rules/retention_words.json"))
f4 = [r for r in rows if r["id"] == "D13" and r["ok"] and r["fixture"] == "case"][0]
KEYS = ("section","kind","metric","windows","segment","event","age")
base = {k: f4[k] for k in KEYS}
T = f4["text"]
print(T)
INST = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"
assert INST in T
fx = fixture("case"); val = {e.location: e for e in fx.ledger}
for c in f4["cites"]:
    if c.startswith("installs") or c.startswith("window"):
        print("  cite", c[-70:], "=", val[c].text)
def P(label, text, cites, **f):
    out = run(text, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label); [print("      ", o[:140]) for o in out[:2]]
P("true", T, f4["cites"], **base)
for lab, new in [("6 of the 7", "on 6 of the 7 days"), ("2 of the 14", "on 2 of the 14 days"), ("11 of the 7", "on 11 of the 7 days"), ("7 of the 6", "on 7 of the 6 days"), ("1 of the 1", "on 1 of the 1 day")]:
    P(lab, T.replace("on 7 of the 7 days", new), f4["cites"], **base)
print("--- copy error from the preceding frame")
P("11 of the 14 in the installs clause", T.replace("on 7 of the 7 days", "on 11 of the 14 days"), f4["cites"], **base)
# where sentence: drop window.length_days
wh = [r for r in rows if r["id"] == "D13-installs" and r["ok"]][0]
wbase = {k: wh[k] for k in KEYS}
print(wh["text"]); print([c[-60:] for c in wh["cites"]])
P("where true", wh["text"], wh["cites"], **wbase)
P("where without window.length_days", wh["text"], [c for c in wh["cites"] if not c.startswith("window")], **wbase)
P("where 7 of the 14 (cites with window.length_days = 7)", wh["text"].replace("7 of the 7", "7 of the 14"), wh["cites"], **wbase)
