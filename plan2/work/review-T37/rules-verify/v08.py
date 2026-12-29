import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
def C(stat, seg=IOS, ev="ev5", age="1"):
    return L("contrast", seg=seg, ev=ev, age=age, stat=stat)
EV5 = L("event", ev="ev5", stat="description")
CAV = L("coverage", stat="caveat")
REL = L("relation", metric=DAU, win="W1", seg=IOS, ev="ev5", stat="in_window")
CC = [EV5, REL, CAV, C("rate_from"), C("rate_before"), C("days_each_side"), DEF()]
TXT = "iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 days before."
F5 = dict(section="coincides", kind="coincides", metric=D1, windows="W1", segment=IOS, event="ev5", age="1")
import json
rows = json.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests/data/rules/contrast.json"))
for r in rows:
    if "iOS 3.4 has iOS installs retaining" in r["text"]:
        print({k: r[k] for k in ("id","ok","metric","age","segment","event","fixture","kind","section")}, r["text"][:80])
def P(label, cites, **f):
    out = run(TXT, cites, "retention6w", **f)
    print(("PASS " if not out else "FAIL ") + label); [print("      ", o[:150]) for o in out[:3]]
P("declared D1, def cited", CC, **F5)
P("declared D1, def NOT cited", CC[:-1], **F5)
for m in ("none", DAU):
    f = dict(F5, metric=m)
    P(f"declared {m}, def NOT cited", CC[:-1], **f)
