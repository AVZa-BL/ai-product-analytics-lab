import sys; sys.path.insert(0, ".")
import mk
from analyst_iv_diagnose import tables
# a campaign 2026-11-01..2026-11-22 whose last day is the day before the onset (2026-11-23); scope all
ev = [("2026-11-01", "2026-11-22", "campaign", "all", "", "Promo: store featuring"),
      ("2026-11-01", "", "campaign", "all", "", "Point: same start, no end")]
folder, cur, base = mk.scenario({"iOS": (3000, 2400), "Android": (2000, 2000)}, ev)
prep = mk.run(folder)
print("\n".join(tables.events_table(prep.ledger)))
for e in ("ev1", "ev2"):
    print("\n".join(l for l in tables.gate_line(prep.gates, e, final=False) if l.lstrip().startswith(("4", "ev"))))
