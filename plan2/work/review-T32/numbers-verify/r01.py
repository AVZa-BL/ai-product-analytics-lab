import sys; sys.path.insert(0, ".")
import mk
from analyst_iv_diagnose import tables
# own numbers: iOS +120, Android -110 => net +10 against gross 230
ev = [("2026-11-20", "", "release", "platform=iOS", "", "A: x"),
      ("2026-11-20", "", "release", "platform=Android", "", "B: y"),
      ("2026-11-20", "", "release", "all", "", "C: z")]
folder, cur, base = mk.scenario({"iOS": (3000, 3120), "Android": (2000, 1890)}, ev)
prep = mk.run(folder)
print("\n".join(tables.events_table(prep.ledger)))
for e in ("ev1", "ev2", "ev3"):
    print("\n".join(tables.gate_line(prep.gates, e, final=False))); print()
