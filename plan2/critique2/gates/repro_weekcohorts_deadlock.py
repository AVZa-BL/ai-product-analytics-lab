"""Reproducer: with week-grain cohorts (ledger recipe `weekcohorts`) the gate of ev5 is open and the rival acquisition
fits, but no product action can be written: condition 5 wants the installs statement, which needs the daily installs
entries; the clause the ledger allows (`the daily installs of the scope were not read`) is refused by D16."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from lib import *
fx = fixture("weekcohorts")
g = next(g for g in fx.gates.events if g.ev == "ev5")
print("gate:", g.state, "| rival:", g.rival, "| actions offered:", fx.gates.actions)
cites = have(fx, PA("ev5") + [rel("ev5", "lag_start")] + [inst("change_pct")])
base = free_text(fx, "ev5", with_f3=True)
for label, variant in [("no installs clause", None),
                       ("daily-installs-not-read clause", "the daily installs of the scope were not read"),
                       ("installs fell + not-read clause", "iOS installs fell 49.40%; the daily installs of the scope were not read")]:
    t = base if variant is None else base.rstrip(".") + "; " + variant + "."
    attempt("G weekcohorts", label, fx, [acq(fx), free_row(fx, t, cites=cites)], True)
