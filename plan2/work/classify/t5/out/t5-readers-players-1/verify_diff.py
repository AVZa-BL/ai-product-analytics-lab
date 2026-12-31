import random, hashlib, sys, pickle
from datetime import date
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table, Table

random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
texts = (["2026-11-%02d" % d for d in range(1, 31)] + ["2024-02-29", "2023-02-29", "0001-01-01", "0000-01-01", "9999-12-31",
    "2026-02-30", "2026-13-01", "2026-00-10", "2026-11-00", "26-11-01", "", " 2026-11-01", "2026-11-01 ", "2026-11-01\n",
    "٢٠٢٦-١١-٠١", "2026-11-1", "2026/11/01", "2026-W45", "2026-11-01T00:00", "x" * 5000, "9" * 5000])
ids = ["a", "b", "c", "d", "", "p é", "é"]
out = []
for trial in range(600):
    rows = []
    for _ in range(random.randint(1, 60)):
        d = random.choice(texts[:12] if trial % 3 == 0 else texts)
        s = random.choice(texts[:12] if trial % 3 == 0 else texts)
        i = random.choice(ids)
        rows.append('"%s","%s","%s"' % (i, d.replace('"', '""'), s.replace('"', '""')))
    cols = random.choice([["player_id", "date", "first_seen"], ["date", "first_seen", "player_id"]])
    body = {"player_id": 0, "date": 1, "first_seen": 2}
    lines = []
    for r in rows:
        cells = r.split('","')
        cells[0] = cells[0][1:]; cells[-1] = cells[-1][:-1]
        # re-split is unsafe for odd texts; rebuild instead
    text = ",".join(cols) + "\n"
    import csv, io
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(cols)
    for _ in range(len(rows)):
        rec = {"player_id": random.choice(ids), "date": random.choice(texts), "first_seen": random.choice(texts if trial % 2 else texts[:12])}
        w.writerow([rec[c] for c in cols])
    data = buf.getvalue().encode()
    if trial % 2 == 0:  # a clean table: one first_seen per player, each player once a day
        fs = {i: random.choice(texts[:30]) for i in ids if i}
        seen = set(); buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(cols)
        for _ in range(random.randint(1, 80)):
            i = random.choice(list(fs)); d = random.choice(texts[:30])
            if (i, d) in seen: continue
            seen.add((i, d)); rec = {"player_id": i, "date": d, "first_seen": fs[i]}
            w.writerow([rec[c] for c in cols])
        data = buf.getvalue().encode()
    try:
        r = read_players(read_table("players.csv", data))
        out.append(("ok", sorted((k, sorted(v)) for k, v in r[0].items()), sorted(r[1].items()), [type(k).__name__ for k in r[0]], type(r[1]).__name__, list(r[0]), list(r[1])))
    except InputError as e:
        out.append(("err", str(e), e.problems, type(e).__name__))
    except Exception as e:
        out.append(("exc", type(e).__name__, str(e)))
kinds = {k: sum(1 for o in out if o[0] == k) for k in ("ok", "err", "exc")}
print(kinds, hashlib.sha256(repr(out).encode()).hexdigest()[:16])
