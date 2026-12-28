import random, datetime as dt, csv, shutil, tempfile
from pathlib import Path
import gen_life, life, harness, ref
from analyst_iv_diagnose import tables
from analyst_iv_diagnose.report import render_markdown

def show_life(prep, label):
    print("==", label, "questions:", prep.questions)
    print([ (c.name, c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
    print("\n".join(tables.lifecycle_table(prep.ledger)))
    print("blockers:", [b.code for b in prep.gates.blockers])

if __name__ != "__main__": raise SystemExit
rnd = random.Random(5)
# C. day pair whose players file lacks the day d-14 altogether
folder, cur, base, world = gen_life.day_pair(rnd, dt.date(2026, 11, 29), n=60, special=False)
rows = list(csv.reader(open(folder / "players.csv")))
head, body = rows[0], rows[1:]
drop = (cur[0] - dt.timedelta(days=14)).isoformat()
body = [r for r in body if r[1] != drop]
with open(folder / "players.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)
prep = harness.run(folder, roles=("header", "breakdown", "players"), current=cur[0].isoformat(), base=base[0].isoformat())
show_life(prep, "C: players file lacks d-14 (the day before the base)")
out, n, r = life.compare_life(folder, prep, cur, base)
print("ref W0", r["W0"])

# D. week pair; players file starts on Wednesday of the 'before' week
folder, cur, base, world = gen_life.week_pair(rnd, dt.date(2026, 11, 23), n=60, special=False)
before0 = base[0] - dt.timedelta(days=7)
rows = list(csv.reader(open(folder / "players.csv")))
head, body = rows[0], rows[1:]
cut = (before0 + dt.timedelta(days=2)).isoformat()
body = [r for r in body if r[1] >= cut]
with open(folder / "players.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)
prep = harness.run(folder, roles=("header", "breakdown", "players"))
show_life(prep, "D: week pair, players file starts on the Wednesday of the week before the base week")
