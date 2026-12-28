import bound, harness
from analyst_iv_diagnose import tables
folder = bound.scenario({"iOS": (1000, 1055), "Android": (1000, 954)}, scopes=("platform=iOS", "platform=Android", "all"))
prep = harness.run(folder)
print("\n".join(tables.events_table(prep.ledger)))
print()
for ev in ("ev1", "ev2", "ev3"):
    print("\n".join(tables.gate_line(prep.gates, ev, final=False)))
    print()
for e in prep.ledger:
    pass
