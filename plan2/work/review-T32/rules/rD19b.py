from lib import *
R = rows("reasons")
BASE = next(r for r in R if r["id"]=="D15" and r["ok"] and r["cause_kind"]=="release_content")
ACQ = next(r for r in rows("gates") if r["id"]=="D15-shape" and r["ok"])
def t(text, **kw): return dict(BASE, text=text, **kw)
show("K0 base", BASE, True)
show("K1 'cohort quality' as hypothesis subject (acq)", dict(ACQ, text="Cohort quality is one hypothesis for the iOS fall of -12.07%."), None)
show("K2 'The release hit everyone' hypothesis", t("The release hit everyone is one hypothesis for the iOS fall of -12.07%."), None)
show("K3 'cohort quality' in release hypothesis", t("A change in the iOS 3.4 cohort quality is one hypothesis for the iOS fall of -12.07%."), None)
show("K4 'the release hit everyone' in release hypothesis", t("A change in the iOS 3.4 tutorial that hit everyone is one hypothesis for the iOS fall of -12.07%."), None)
# what_moved describes with distinguishable from sampling noise
mv = [loc("movement", metric=M, win="W1", seg="all", stat="change_pct"), 'window|win="W1"|stat="dates"']
def W(text): return mk(text, mv, section="what_moved", kind="describes", fixture="case", metric=M, segment="all", event="none")
show("K5 base what_moved", W("Daily active players fell 12.07%."), None)
show("K6 'distinguishable from sampling noise' w/o interval entries", W("Daily active players fell 12.07%, which is distinguishable from sampling noise."), False)
show("K7 'not distinguishable from sampling noise' w/o interval entries", W("Daily active players fell 12.07%, which is not distinguishable from sampling noise."), False)
show("K8 'binomial noise only' w/o interval entries", W("Daily active players fell 12.07% (binomial noise only)."), False)
show("K9 'significant'", W("Daily active players fell 12.07%, which is statistically significant."), None)
