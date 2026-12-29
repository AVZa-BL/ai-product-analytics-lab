"""VERB2-08: product advice written as an ordinary sentence (kind describes) passes; D16 and the free-text notice bind only kind acts."""
from repro_common import *
ts = [("control", "Daily active players fell 7.99%."), ("revert", "Daily active players fell 7.99%; revert the last app change."),
      ("we recommend", "Daily active players fell 7.99%; we recommend reverting the last app change."),
      ("should be rolled back", "Daily active players fell 7.99%; the last app change should be rolled back."),
      ("hold off", "Daily active players fell 7.99%; hold off on the next app change."),
      ("typed D16 sentence, same advice: refused", None)]
rows = []
for l, t in ts[:-1]:
    r = ctx_reco(t); r["action"] = "provide_data"; rows.append((f"recommendations/provide_data: {l}", r))
    rows.append((f"what_moved: {l}", ctx_what(t)))
report([l for l, _ in rows if "control" not in l], rows)
