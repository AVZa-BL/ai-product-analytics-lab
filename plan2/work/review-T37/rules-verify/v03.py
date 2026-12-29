import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/rules-verify")
from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
LK, LM = L("looks", stat="k"), L("looks", stat="m")
INT = [ret("newcombe_low"), ret("newcombe_high"), ret("interval_level")]
BASE = [mov("change_pp"), DEF()] + INT + [LM, LK]
for fxn in ("case", "lag1", "lag2", "lag3"):
    fx = fixture(fxn)
    val = {e.location: e for e in fx.ledger}
    states = sorted({(e.location.split('|seg=')[1].split('|')[0], e.location.split('|age=')[1].split('|')[0], e.text) for e in fx.ledger if e.location.startswith("retention") and 'stat="cell_state"' in e.location})
    print(fxn, "cell states:", states[:6])
    k = val[LK].text; m = val[LM].text
    chg = val[mov("change_pp")]
    lo, hi, lvl = val[INT[0]].text, val[INT[1]].text, val[INT[2]].text
    print("   change", chg.text, "int", lo, hi, lvl)
    lo_s = f"{float(lo)*100:.2f}"; hi_s = f"{float(hi)*100:.2f}"
    T = f"The change of {float(chg.text)*100:.2f} pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval {lo_s} to {hi_s} pp at the {float(lvl):.0f}% level; {k} of {m} looks exceeded)."
    out = run(T, BASE, fxn, **M)
    print("   ", "PASS" if not out else "FAIL", out[:3])
