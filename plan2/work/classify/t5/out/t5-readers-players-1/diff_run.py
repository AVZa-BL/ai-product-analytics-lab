import random, time, pickle, sys
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table
import analyst_iv_diagnose.readers.players as P
calls = {"n": 0}
orig = P.parse_day
def counting(t):
    calls["n"] += 1
    return orig(t)
P.parse_day = counting
random.seed(7)
days = ["2026-11-%02d" % d for d in range(1, 29)] + ["2026-02-30", "2026-13-01", "26-11-01", "", " 2026-11-01", "2026-11-01\n", "٢٠٢٦-١١-٠١", "2026-11-1"]
out = []
for trial in range(300):
    rows = []
    for _ in range(random.randint(1, 40)):
        rows.append("%s,%s,%s" % (random.choice(["a", "b", "c", ""]), random.choice(days), random.choice(days)))
    text = "player_id,date,first_seen\n" + "\n".join(rows) + "\n"
    try:
        r = read_players(read_table("players.csv", text.encode()))
        out.append(("ok", sorted((k, sorted(v)) for k, v in r[0].items()), sorted(r[1].items())))
    except InputError as e:
        out.append(("err", str(e), e.problems))
    except Exception as e:
        out.append(("exc", type(e).__name__, str(e)))
import hashlib
print(len(out), sum(1 for o in out if o[0] == "ok"), sum(1 for o in out if o[0] == "err"), sum(1 for o in out if o[0] == "exc"))
print(hashlib.sha256(repr(out).encode()).hexdigest()[:16], "parse_day calls:", calls["n"])
