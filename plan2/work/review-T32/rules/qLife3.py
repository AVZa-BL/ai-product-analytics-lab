from lib import *
DM = "Daily active players"
mv = [loc("movement", metric=DM, win="W1", seg="all", stat="change_pct"), 'window|win="W1"|stat="dates"']
def W(text, cites=None, **kw):
    return mk(text, cites or mv, section="what_moved", kind="describes", fixture="daypair", metric=DM, segment="all", event="none", **kw)
show("N0 base", W("Daily active players fell 13.27%."), True)
show("N1 players quit (movement only)", W("Daily active players fell 13.27% as players quit."), None)
show("N2 lost for good (movement only)", W("Daily active players fell 13.27% and the lost players are lost for good."), None)
show("N3 hazard (movement only)", W("Daily active players fell 13.27% and the hazard rose."), None)
show("N4 churned (movement only)", W("Daily active players fell 13.27% as players churned."), None)
show("N5 players left (movement only)", W("Daily active players fell 13.27% as players left."), None)
PM = "Active players in the window"
def lc(stat, w="W1"): return loc("lifecycle", metric=PM, win=w, seg="all", stat=stat)
WD = 'window|win="W1"|stat="dates"'
CHK = 'check|name="late_arriving_data"|stat="state"'
def L(text, cites=None):
    return mk(text, cites or [lc("churned"), lc("active_before"), WD], section="where", kind="describes", fixture="daypair", metric=PM, segment="all", event="none")
B = "5,589 of the 5,997 players active on 2026-11-22 were inactive on 2026-11-29"
print("-- churn forms with check cited, lifecycle sentence")
show("NC1 'churned' + check, 'for good' ", L(f"{B} (churned), lost for good.", [lc("churned"), lc("active_before"), WD, CHK]), False)
show("NC2 'churn' noun + check ok? ", L(f"{B} (churn).", [lc("churned"), lc("active_before"), WD, CHK]), None)
show("NC3 'churned' with check, 'players have churned for good' ", L(f"{B} (churned for good).", [lc("churned"), lc("active_before"), WD, CHK]), False)
show("NC4 'churned' with check, 'players who churned' ", L(f"{B}, the players who churned.", [lc("churned"), lc("active_before"), WD, CHK]), None)
show("NC5 'churned' + check cited, 'meaning they will not return'", L(f"{B} (churned) and will not return.", [lc("churned"), lc("active_before"), WD, CHK]), None)
show("NC6 flow 'retained' etc: 'retained' ", L(f"{B}, 408 were retained.", [lc("churned"), lc("retained"), lc("active_before"), WD]), None)
show("NC7 lifecycle sentence 'are no longer players'", L(f"{B}, so they are no longer players."), None)
show("NC8 lifecycle: 'dropped'", L(f"{B}, so they dropped."), None)
show("NC9 lifecycle quick ratio wording 'replace'", L(f"{B}, replaced by new players."), None)
