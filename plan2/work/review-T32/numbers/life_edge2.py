import random, datetime as dt, csv
import gen_life, life, harness
from analyst_iv_diagnose import tables
rnd = random.Random(5)
folder, cur, base, world = gen_life.day_pair(rnd, dt.date(2026, 11, 29), n=60, special=False)
rows = list(csv.reader(open(folder / "players.csv")))
head, body = rows[0], rows[1:]
drop = base[0].isoformat()   # the base day d-7
body = [r for r in body if r[1] != drop]
with open(folder / "players.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)
prep = harness.run(folder, roles=("header", "breakdown", "players"), current=cur[0].isoformat(), base=base[0].isoformat())
print([ (c.name, c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
print("\n".join(tables.lifecycle_table(prep.ledger)))
out, n, r = life.compare_life(folder, prep, cur, base)
print("diffs vs ref (ref also reads the file as given):", out)
# what the truth would be with the day present
