from vfx import *
LM = "Active players in the window"
def lc(stat): return f'lifecycle|metric="{LM}"|win="W1"|seg="all"|stat="{stat}"'
WD = 'window|win="W1"|stat="dates"'
CK = 'check|name="late_arriving_data"|stat="state"'
def row(text, cites):
    return mk(text, cites, "daypair", section="where", kind="describes", metric=LM, segment="all", event="none")
base = [lc("churned"), lc("active_before"), WD]
t = "5,589 of the 5,997 players active on 2026-11-22 {} by 2026-11-29."
show("ok churned+check", row("5,589 of the 5,997 players active on 2026-11-22 were inactive on 2026-11-29 (churned in this table's sense); late-arriving data could not be checked.", base+[CK]), True)
show("churned no check", row("5,589 of the 5,997 players active on 2026-11-22 had churned by 2026-11-29.", base), False)
for w in ("were churning", "churns", "the churners", "quits", "were quitting", "the quitters", "few survive", "players have left"):
    show(f"inflection '{w}'", row(f"5,589 of the 5,997 players active on 2026-11-22, {w}, on 2026-11-29.", base), None)
