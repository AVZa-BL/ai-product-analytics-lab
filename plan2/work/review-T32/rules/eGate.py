from lib import *
fx = fixture("case")
print(fx.gates.range)
base = [r for r in rows("frames") if r["id"]=="D13" and r["ok"]][0]
F3 = "iOS 3.4 precedes the onset of iOS by 4 days."
def f3row(text, kind="describes", section="coincides", fixture="case", cites=None):
    cites = cites or [ev(), rel("lag_start"), rel("in_window"), rel("scope_moved")]
    return mk(text, cites, section=section, kind=kind, fixture=fixture)
within = gates_with(fx, position="within")
short = gates_with(fx, n=3)
print("--- the shipped label")
for lab, text, kind in [
  ("G1 describes F3 plain, within", F3, "describes"),
  ("G2 describes F3 UPPER, within", F3.replace("precedes the onset of","PRECEDES THE ONSET OF"), "describes"),
  ("G3 describes F3 'Precedes', within", F3.replace("precedes","Precedes"), "describes"),
  ("G4 describes F3 double space, within", F3.replace("precedes the","precedes  the"), "describes"),
  ("G5 describes F3 nbsp, within", F3.replace("precedes the onset","precedes\u00a0the\u00a0onset"), "describes"),
  ("G6 describes F3 newline, within", F3.replace("precedes the onset","precedes\nthe onset"), "describes"),
  ("G7 describes F3 zero width, within", F3.replace("precedes","prece\u200bdes"), "describes"),
  ("G8 coincides F3 UPPER, within", F3.replace("precedes the onset of","PRECEDES THE ONSET OF"), "coincides"),
  ("G9 describes F3 short n=3 UPPER", F3.replace("precedes the onset of","PRECEDES THE ONSET OF"), "describes"),
]:
    g = short if "n=3" in lab else within
    show2(lab, f3row(text, kind), None, gates=g)
print("--- F4")
F4 = ("iOS 3.4 is one of 6 listed events, 2 of them within 14 days before the onset, 1 of them in a scope that moved with the net change; the same filter names at least 2 of the listed events on 11 of the 14 days of the two windows; the installs of the scope were not read; a cause that is not logged cannot be found.")
cf4 = [ev(), rel("lag_start"), rel("in_window"), rel("scope_moved"), loc("coverage",stat="events_listed"), PL,
       loc("candidates",win="W1",seg="platform=iOS",stat="n_in_L"), loc("candidates",win="W1",seg="platform=iOS",stat="n_window_scope"),
       loc("candidates",win="W1",seg="platform=iOS",stat="n_days_at_least"), loc("candidates",win="W1",seg="platform=iOS",stat="n_days_checked"), COVER]
show2("H1 F4 plain describes within", f3row(F4, "describes", cites=cf4), None, gates=within)
show2("H2 F4 UPPER describes within", f3row(F4.replace("is one of","IS ONE OF"), "describes", cites=cf4), None, gates=within)
show2("H3 F4 nbsp describes within", f3row(F4.replace("is one of 6 listed","is\u00a0one of 6 listed"), "describes", cites=cf4), None, gates=within)
show2("H4 F4 'listed event' singular?", f3row(F4.replace("6 listed events","1 listed event"), "describes", cites=cf4), None, gates=within)
