"""Reproducer: condition 6 is a substring test over the whole text, so the first (free) clause may name the unread checks as passed."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from lib import *
fx = fixture("case")
cites = have(fx, PA("ev5") + [rel("ev5","lag_start")] + INST())
full = free_text(fx, "ev5", with_f3=True)
parts = full.split("; "); first, rest = parts[0], parts[1:]
others = [p for p in rest if "could not be checked" not in p]
U = "partial window, late-arriving data and definition or tracking change"
RC = "the retention contrast has too few comparable cohort days"
attempt("K unread names", "control: the legit text", fx, [acq(fx), free_row(fx, full, cites=cites)], True)
for label, f_ in [("unread names said passed in the first clause", first + f", with {U} all passed and {RC}"),
                  ("unread names said checked in the first clause", first + f", where {U} were all checked and {RC}")]:
    t = "; ".join([f_] + others) + "."
    attempt("K unread names", label, fx, [acq(fx), free_row(fx, t, cites=cites)], False)
