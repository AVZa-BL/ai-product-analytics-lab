import time
from datetime import date, timedelta
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table
rows = []
for n in range(116229):
    d = (date(2026, 11, 9) + timedelta(days=n % 21)).isoformat()
    rows.append("p%d,%s,2026-11-01" % (n // 21 * 21 + n % 21 if False else n, d))
data = ("player_id,date,first_seen\n" + "\n".join(rows) + "\n").encode()
table = read_table("players.csv", data)
best = 1e9
for _ in range(3):
    t = time.perf_counter(); read_players(table); best = min(best, time.perf_counter() - t)
print("best read_players seconds:", round(best, 3))
