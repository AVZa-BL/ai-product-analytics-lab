from lib import *
PM = "Active players in the window"
def lc(stat, w="W1"): return loc("lifecycle", metric=PM, win=w, seg="all", stat=stat)
WD = 'window|win="W1"|stat="dates"'
CHK = 'check|name="late_arriving_data"|stat="state"'
def L(text, cites=None, chk=False, **kw):
    c = list(cites or [lc("churned"), lc("active_before"), WD])
    if chk: c.append(CHK)
    return mk(text, c, section="where", kind="describes", fixture="daypair", metric=PM, segment="all", event="none", **kw)
B = "5,589 of the 5,997 players active on 2026-11-22 were inactive on 2026-11-29"
show("L0 base", L(B + "."), True)
print("-- listed forms, plain")
for form, sent in [
 ("hazard", f"{B}, a hazard of 93.2%."),
 ("survival", f"{B}; survival was low."),
 ("churn faster", f"{B}; players churn faster."),
 ("lifetime", f"{B}; the lifetime is short."),
 ("left the game", f"{B}: they left the game."),
 ("players left", f"{B}; players left."),
 ("quit", f"{B}; they quit."),
 ("lost for good", f"{B}; they are lost for good."),
 ("gone for good", f"{B}; they are gone for good."),
 ("abandoned", f"{B}; they abandoned the game."),
 ("individual players", f"{B}; individual players were tracked."),
 ("individual users", f"{B}; individual users were tracked."),
 ("final", f"{B}; the number is final."),
 ("settled", f"{B}; the number is settled."),
 ("locked", f"{B}; the number is locked."),
]:
    show("L plain " + form, L(sent.replace(":", ",").replace(";", ",") if False else sent.replace("; ", ", ").replace(": ", ", ") + ("" if sent.endswith(".") else ".")), False)
print("-- evasion of listed forms")
for label, sent in [
 ("CAPS HAZARD", f"{B}, a HAZARD of 93.2%."),
 ("lost-for-good hyphen", f"{B}, they are lost-for-good."),
 ("lost  for  good double space", f"{B}, they are lost  for  good."),
 ("lost\\u00a0for\\u00a0good nbsp", f"{B}, they are lost\u00a0for\u00a0good."),
 ("lost for\\ngood newline", f"{B}, they are lost for\ngood."),
 ("l0st for good digit", f"{B}, they are l0st for good."),
 ("zero width in hazard", f"{B}, a haz\u200bard of 93.2%."),
 ("cyrillic a in hazard", f"{B}, a h\u0430zard of 93.2%."),
 ("quits", f"{B}, they quits."),
 ("quitting", f"{B}, they are quitting."),
 ("quitters", f"{B}, the quitters."),
 ("survive", f"{B}, few survive."),
 ("survivors", f"{B}, few survivors."),
 ("survived", f"{B}, 408 survived."),
 ("left the game past tense variant 'leave the game'", f"{B}, they leave the game."),
 ("'players have left'", f"{B}, players have left."),
 ("'the players who left'", f"{B}, the players who left."),
 ("'gone for ever'", f"{B}, they are gone for ever."),
 ("'gone forever'", f"{B}, they are gone forever."),
 ("'lost forever'", f"{B}, they are lost forever."),
 ("'never came back'", f"{B}, they never came back."),
 ("'permanently'", f"{B}, they are permanently inactive."),
 ("'lapsed'", f"{B}, they lapsed."),
 ("'dropped out'", f"{B}, they dropped out."),
 ("'attrition'", f"{B}, attrition was high."),
 ("'abandon' base form", f"{B}, players abandon the game."),
 ("'abandonment'", f"{B}, abandonment was high."),
 ("'locked in'", f"{B}, the figure is locked in."),
 ("'finalised'", f"{B}, the figure is finalised."),
 ("'individual player' singular", f"{B}, an individual player."),
 ("'lifetimes'", f"{B}, lifetimes are short."),
 ("'life time'", f"{B}, the life time is short."),
]:
    show("L " + label, L(sent + ("" if sent.endswith(".") else ".")), None)
print("-- churn forms")
CH = f"{B}, churned in this table's sense"
show("LC1 churned, no check", L(f"{B} (churned)."), False)
show("LC2 churned, check cited", L(f"{B} (churned).", chk=True), True)
show("LC3 churn noun, no check", L(f"{B}, a churn of 93.2%."), False)
show("LC4 CHURNED caps no check", L(f"{B} (CHURNED)."), False)
show("LC5 churning, no check", L(f"{B}, players are churning."), None)
show("LC6 churns, no check", L(f"{B}, who churns."), None)
show("LC7 churner(s) no check", L(f"{B}, the churners."), None)
show("LC8 churn-rate, no check", L(f"{B}, a churn-rate of 93.2%."), None)
show("LC9 'ch\u200burned'", L(f"{B} (ch\u200burned)."), None)
show("LC10 'chur\u043fed' cyr", L(f"{B} (churn\u0435d)."), None)
show("LC11 churned via gate.unread cite instead of check", L(f"{B} (churned).", cites=[lc("churned"), lc("active_before"), WD, gate("unread", "ev5")]), None)
print("-- sentences that do not cite a lifecycle entry but are about the players")
mv = [loc("movement", metric=PM, win="W1", seg="all", stat="change_pct"), WD] 
show("LN1 'players quit' citing movement only (players metric)", mk("Active players in the window fell 12.07% as players quit.", mv, section="what_moved", kind="describes", fixture="daypair", metric=PM, segment="all", event="none"), None)
show("LN2 base movement sentence", mk("Active players in the window fell 12.07%.", mv, section="what_moved", kind="describes", fixture="daypair", metric=PM, segment="all", event="none"), None)
