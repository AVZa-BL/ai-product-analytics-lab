import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
LK, LM = L("looks", stat="k"), L("looks", stat="m")
IOSM = dict(metric=D1, age="1", segment=IOS, windows="W1")
def rseg(stat, seg): return L("retention", metric=D1, win="W1", dim="platform", seg=seg, age="1", stat=stat)
SEGD = [spl("rate_change_pp", seg=IOS), DEF(), rseg("newcombe_low", IOS), rseg("newcombe_high", IOS), rseg("interval_level", IOS), LM, LK]
INT = [ret("newcombe_low"), ret("newcombe_high"), ret("interval_level")]
SEGT = [spl("rate_change_pp", seg=IOS), DEF()] + INT + [LM, LK]
fx = fixture("case")
val = {e.location: e for e in fx.ledger}
print("iOS rate_change_pp", val[spl("rate_change_pp", seg=IOS)].text, "int", val[rseg("newcombe_low", IOS)].text, val[rseg("newcombe_high", IOS)].text)
def P(label, t, cites, **f):
    out = run(t, cites, "case", **f)
    print(("PASS " if not out else "FAIL ") + label); [print("      ", o[:150]) for o in out[:3]]
for d in ("distinguishable", "not distinguishable"):
    P(f"iOS own interval (includes 0) {d}", f"The change of +1.51 pp in iOS D1 retention of installs is {d} from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).", SEGD, **IOSM)
P("iOS with total interval written", "The change of +1.51 pp in iOS D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).", SEGT, **IOSM)
M = dict(metric=D1, age="1", segment="all", windows="W1")
BASE = [mov("change_pp"), DEF()] + INT + [LM, LK]
P("synonym chance", "The change of -2.08 pp in D1 retention of installs is distinguishable from chance (Newcombe interval -3.92 to -0.24 pp at the 95% level).", [mov("change_pp"), DEF()] + INT, **M)
P("synonym excludes zero", "The Newcombe interval of -3.92 to -0.24 pp for D1 retention of installs excludes zero at the 95% level.", [mov("change_pp"), DEF()] + INT, **M)
