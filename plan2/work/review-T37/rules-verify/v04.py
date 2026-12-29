import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
LK, LM = L("looks", stat="k"), L("looks", stat="m")
INT = [ret("newcombe_low"), ret("newcombe_high"), ret("interval_level")]
BASE = [mov("change_pp"), DEF()] + INT + [LM, LK]
fx = fixture("case")
val = {e.location: e for e in fx.ledger}
print("k", val[LK].text, "m", val[LM].text)
for dist in ("distinguishable", "not distinguishable"):
    T = f"The change of -2.08 pp in D1 retention of installs is {dist} from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded)."
    out = run(T, BASE, "case", **M)
    print("total (excludes 0) ->", dist, "PASS" if not out else "FAIL", out[:2])
# iOS own interval
IOS_INT = [ret("newcombe_low", seg=IOS), ret("newcombe_high", seg=IOS), ret("interval_level", seg=IOS)]
for l in IOS_INT:
    print(l, val[l].text if l in val else "NA")
IOS_DEF = ret("definition", seg=IOS)
print("ios def", IOS_DEF in val)
