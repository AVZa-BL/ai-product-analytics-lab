import random, datetime as dt, csv
import gen_life, harness
from analyst_iv_diagnose import tables
rnd = random.Random(11)
folder, cur, base, world = gen_life.day_pair(rnd, dt.date(2026, 11, 29), n=40, special=True)
rows = list(csv.reader(open(folder / "breakdown.csv")))
for r in rows[1:]:
    if r[0] == cur[0].isoformat() and r[1] == "(total)":
        r[2] = str(int(r[2]) + 1)
    if r[0] == base[0].isoformat() and r[1] == "(total)":
        r[2] = str(int(r[2]) + 2)
with open(folder / "breakdown.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(rows)
prep = harness.run(folder, roles=("header", "breakdown", "players"), current=cur[0].isoformat(), base=base[0].isoformat())
print([(c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
print("\n".join(tables.lifecycle_table(prep.ledger)[:6]))
print([b.code for b in prep.gates.blockers])
