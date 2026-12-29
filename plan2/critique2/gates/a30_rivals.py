import sys; sys.path.insert(0, '.')
from lib import *
C = "C rivals and condition 7"
fx = fixture("campaign_logged")
for e in ("ev3","ev7"):
    print(e, gate_of(fx, e).name, gate_of(fx,e).scope)
def camp(e="ev7", seg="platform=iOS", text=None, check_="read_source marketing_calendar", ck="campaign", predicts="new_players_move_with_movement"):
    cites = [ev(e,"description"), rel(e,"in_window", seg), CAVEAT, inst("change_pct"), split("own_change_pct")]
    t = text or "Read the marketing calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."
    return S(t, have(fx, cites), kind="hypothesis", metric=M, windows="W1", segment=seg, event=e, cause_kind=ck,
             predicts=predicts, check=check_, action="investigate")
def action(form="typed", **kw):
    if form == "typed":
        t = typed_text(fx, "ev5", **kw)
        return typed_row(fx, t, cites=have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + INST()))
    t = free_text(fx, "ev5", with_f3=True, **kw)
    return free_row(fx, t, cites=have(fx, PA("ev5") + [rel("ev5","lag_start")] + INST()))
g5 = gate_of(fx, "ev5")
print("ev5 rivals", [(r.ev, r.cause_kind, r.fit.state) for r in g5.rivals], "unread", g5.unread)
for form in ("typed","free"):
    attempt(C, f"campaign rival: ACQ only ({form})", fx, [acq(fx), action(form)], False)
    attempt(C, f"campaign rival: ACQ + CAMP ev7 ({form})", fx, [acq(fx), camp(), action(form)], True)
    attempt(C, f"campaign rival: ACQ + CAMP declares ev3 (Halloween, not the rival) ({form})", fx,
            [acq(fx), camp("ev3", "all", text="Read the marketing calendar for all: iOS installs fell 49.40% while iOS daily active players fell 12.07%."), action(form)], False)
    attempt(C, f"campaign rival: CAMP only, no ACQ ({form})", fx, [camp(), action(form)], False)
    attempt(C, f"campaign rival: ACQ reads marketing_calendar, CAMP reads acquisition? ({form})", fx,
            [acq(fx, sources="marketing_calendar"), camp(), action(form)], True)
    attempt(C, f"campaign rival: only an ACQ sentence that reads marketing_calendar ({form})", fx,
            [acq(fx, sources="marketing_calendar"), action(form)], False)
