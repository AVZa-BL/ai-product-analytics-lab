import sys; sys.path.insert(0, '.')
from lib import *
C = "E acts kind carrying a figure"
fx = fixture("case")
cites = have(fx, PA("ev5") + [rel("ev5","lag_start")] + INST())
def freeP(first):
    return free_row(fx, free_text(fx, "ev5", first=first, with_f3=True), cites=cites)
firsts = [
 ("registered 10% 2 weeks (control)", "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group", True),
 ("14% for 14 weeks (L)", "Hold back the iOS 3.4 tutorial from 14% of new iOS players for 14 weeks and compare daily active players with the exposed group", False),
 ("2% for 2 weeks (overlaps=2)", "Hold back the iOS 3.4 tutorial from 2% of new iOS players for 2 weeks and compare daily active players with the exposed group", False),
 ("1% for 1 weeks (in-scope=1)", "Hold back the iOS 3.4 tutorial from 1% of new iOS players for 1 weeks and compare daily active players with the exposed group", False),
 ("49.40% of new iOS players", "Hold back the iOS 3.4 tutorial from 49.40% of new iOS players for 2 weeks and compare daily active players with the exposed group", False),
 ("12.07% of new iOS players", "Hold back the iOS 3.4 tutorial from 12.07% of new iOS players for 4 weeks and compare daily active players with the exposed group", False),
 ("roll back for 7 days (7 of 7)", "Roll back iOS 3.4 for 7 days for iOS players", False),
 ("2 weeks, 4 weeks, no share", "Hold back the iOS 3.4 tutorial from all new iOS players for 4 weeks and compare daily active players with the exposed group", True),
]
for label, first, ok in firsts:
    attempt(C, label, fx, [acq(fx), freeP(first)], ok)
