"""VERB2-09: after/following/since/afterwards/subsequently pass whenever ANY held ISO date is in the sentence, 'since' in its causal sense included; `afterward` is not listed."""
from repro_common import *
INST = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23{}."
CITES = [inst("change_pct"), inst("days_below_base"), win("length_days"), inst("first_day_below_base")]
tails = [("control", ""), ("since fewer ads ran", ", since fewer ads ran"), ("after fewer ads ran", ", after fewer ads ran"), ("following fewer ads", ", following fewer ads"),
         ("afterwards fewer ads ran", ", afterwards fewer ads ran"), ("subsequently", ", subsequently fewer ads ran"), ("because (listed, refused)", ", because fewer ads ran")]
rows = [(l, row(INST.format(t), CITES, section="where", segment=IOS)) for l, t in tails]
for l, t in [("no date: afterward", "it began afterward."), ("no date: afterwards (listed, refused)", "it began afterwards.")]:
    rows.append((l, ctx_where("iOS fell 12.07%; " + t)))
report([l for l, _ in rows if "because" not in l and "listed, refused" not in l and l != "control"], rows)
