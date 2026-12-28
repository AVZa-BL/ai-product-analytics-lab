import sys; sys.path.insert(0, ".")
import mk
from analyst_iv_diagnose import tables
# a clear fall in iOS, Android flat; history is constant so the fall is beyond all earlier changes
ev = [("2026-11-19", "", "release", "platform=iOS", "", "Real: ios release"),
      ("2026-11-19", "", "release", "platform=ios", "", "Typo: lower-case value"),
      ("2026-11-19", "", "release", "platform=Windows", "", "Absent: a platform not in the data"),
      ("2026-11-19", "", "release", "region=EU", "", "NoCol: a dimension not in the data")]
folder, cur, base = mk.scenario({"iOS": (3000, 2400), "Android": (2000, 2000)}, ev)
prep = mk.run(folder)
print("\n".join(tables.events_table(prep.ledger)))
for e in ("ev1", "ev2", "ev3", "ev4"):
    print("\n".join(tables.gate_line(prep.gates, e, final=False)[:4])); print()
