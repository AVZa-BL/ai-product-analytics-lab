import random, datetime as dt, csv
import gen_life, life, harness
from analyst_iv_diagnose import tables
rnd = random.Random(7)
folder, cur, base, world = gen_life.day_pair(rnd, dt.date(2026, 11, 29), n=40, special=False)
# a player active on d-7 and d, whose first_seen is d (a file that contradicts itself)
with open(folder / "players.csv", "a", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Pliar", base[0].isoformat(), cur[0].isoformat()])
    w.writerow(["Pliar", cur[0].isoformat(), cur[0].isoformat()])
# keep the breakdown tie: add 1 to the total of both days (the total row and one platform)
rows = list(csv.reader(open(folder / "breakdown.csv")))
for r in rows[1:]:
    if r[0] in (base[0].isoformat(), cur[0].isoformat()) and r[1] in ("(total)", "iOS"):
        r[2] = str(int(r[2]) + 1)
with open(folder / "breakdown.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerows(rows)
prep = harness.run(folder, roles=("header", "breakdown", "players"), current=cur[0].isoformat(), base=base[0].isoformat())
print([ (c.name, c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
print("\n".join(tables.lifecycle_table(prep.ledger)))
print("blockers:", [(b.code, b.text) for b in prep.gates.blockers if "ident" in b.code or "life" in b.code])
