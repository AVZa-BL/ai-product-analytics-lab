import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
LK, LM = L("looks", stat="k"), L("looks", stat="m")
KL = [mov("change_pp"), DEF(), LM, LK]
fx = fixture("case"); val = {e.location: e for e in fx.ledger}
print("k", val[LK].text, "m", val[LM].text)
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label + " :: " + t[:130]); [print("      ", o[:130]) for o in out[:2]]
P("true 3 of 7", "The change of -2.08 pp in D1 retention of installs: 3 of 7 looks exceeded.", KL, **M)
P("swapped 7 of 3", "The change of -2.08 pp in D1 retention of installs: 7 of 3 looks exceeded.", KL, **M)
P("4 of 7", "The change of -2.08 pp in D1 retention of installs: 4 of 7 looks exceeded.", KL, **M)
P("3 of 3", "The change of -2.08 pp in D1 retention of installs: 3 of 3 looks exceeded.", KL, **M)
P("7 of 7", "The change of -2.08 pp in D1 retention of installs: 7 of 7 looks exceeded.", KL, **M)
