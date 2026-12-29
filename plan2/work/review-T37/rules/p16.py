from probe import *
M = dict(metric=D1, age="1", segment="all", windows="W1")
LK, LM = L("looks", stat="k"), L("looks", stat="m")
INT = [ret("newcombe_low"), ret("newcombe_high"), ret("interval_level")]
BASE = [mov("change_pp"), DEF()] + INT + [LM, LK]
for fxn in ("case", "lag1"):
    fx = fixture(fxn)
    val = {e.location: e for e in fx.ledger}
    k = val[LK].text; m = val[LM].text
    chg = val[mov("change_pp")]
    lo, hi, lvl = val[INT[0]].text, val[INT[1]].text, val[INT[2]].text
    print(fxn, "k", k, "m", m, "change", chg.text, lo, hi, lvl, "cell", val[ret("cell_state")].text)
    lo_s = f"{float(lo)*100:.2f}"; hi_s = f"{float(hi)*100:.2f}"
    T = f"The change of {float(chg.text)*100:.2f} pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval {lo_s} to {hi_s} pp at the {float(lvl):.0f}% level; {k} of {m} looks exceeded)."
    show(f"dist-on-{fxn}", "fail" if fxn == "lag1" else "pass", T, BASE, fxn, **M)
    T2 = f"The change of {float(chg.text)*100:.2f} pp in D1 retention of installs is not distinguishable from sampling noise (binomial noise only)."
    show(f"notdist-on-{fxn}", "fail" if fxn == "lag1" else "pass?", T2, BASE[:5] , fxn, **M)
    # plain contract sentence with provisional cells: 'is printed as provisional'
    show(f"plain-change-{fxn}", "pass", f"D1 retention of installs fell {abs(float(chg.text))*100:.2f} pp between the two windows.", [mov("change_pp"), DEF()], fxn, **M)
