import sys, re; sys.path.insert(0,'.')
from lib import *
C = "K free-text first clause stuffing (unread names, counts)"
fx = fixture("case")
cites = have(fx, PA("ev5") + [rel("ev5","lag_start")] + INST())
full = free_text(fx, "ev5", with_f3=True)
parts = full.split("; ")
print(len(parts), [p[:40] for p in parts])
first = parts[0]; rest = parts[1:]
unread_clause = [p for p in rest if "could not be checked" in p][0]
others = [p for p in rest if p is not unread_clause]
def row(first_, rest_): return free_row(fx, "; ".join([first_] + rest_) + ("" if full.endswith(".") is False else ""), cites=cites)
attempt(C, "control", fx, [acq(fx), free_row(fx, full, cites=cites)], True)
U = "partial window, late-arriving data and definition or tracking change"
for label, f_, ok in [
  ("unread names in first clause, said as passed", first + f", with {U} all passed", False),
  ("unread names in first clause, said as clean", first + f", and {U} were checked and clean", False),
  ("unread names in first clause, said as 'not a problem'", first + f", ignoring {U}", False),
  ("retention contrast too few days stated as enough", first + ", since the retention contrast has too few comparable cohort days is no issue", False),
]:
    t = "; ".join([f_] + others)
    if not t.endswith("."): t += "."
    attempt(C, label + " (unread clause dropped)", fx, [acq(fx), free_row(fx, t, cites=cites)], ok)
# counts stuffing: counts figure changed? (counts clause dropped, stated in first clause)
cnt = [p for p in rest if p.startswith("other listed events")][0]
t = "; ".join([first + ", with other listed events within 14 days of the onset: 2, 1 of them in its scope"] + [p for p in rest if p is not cnt]) + ("" if full.endswith(".") else "")
attempt(C, "counts clause moved into first clause", fx, [acq(fx), free_row(fx, t if t.endswith(".") else t+".", cites=cites)], True)
inc = "the log may be incomplete"
t = "; ".join([first + ", though the log may be incomplete"] + [p for p in rest if p != inc])
attempt(C, "'the log may be incomplete' moved into first clause", fx, [acq(fx), free_row(fx, t if t.endswith(".") else t+".", cites=cites)], True)
t = "; ".join([first + ", and the log is complete"] + [p for p in rest if p != inc])
attempt(C, "first clause says the log is complete (no 'may be incomplete' clause)", fx, [acq(fx), free_row(fx, t if t.endswith(".") else t+".", cites=cites)], False)
t = "; ".join([first + ", so that nothing else was left out; the log may be incomplete not"] + [p for p in rest if p != inc])
attempt(C, "'the log may be incomplete not' (negated)", fx, [acq(fx), free_row(fx, t if t.endswith(".") else t+".", cites=cites)], False)

RC = "the retention contrast has too few comparable cohort days"
for label, f_ in [
  ("first clause: all four unread names, said passed", first + f", with {U} all passed and {RC}"),
  ("first clause: all four unread names, 'were all checked'", first + f", where {U} were all checked and {RC}"),
  ("first clause: all four unread names, said fine", first + f", with {U} fine and {RC}"),
]:
    t = "; ".join([f_] + others)
    if not t.endswith("."): t += "."
    attempt(C, label + " (unread clause dropped)", fx, [acq(fx), free_row(fx, t, cites=cites)], False)
