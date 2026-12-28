import time, io, csv
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.changelog import read_changelog
from analyst_iv_diagnose.errors import InputError
# players: ~19.5 MB, 1.1M rows
rows = ["player_id,date,first_seen"]
rows += [f"p{i},2026-11-{23 + i % 7},2026-01-01" for i in range(1_000_000)]
data = ("\n".join(rows) + "\n").encode()
print("players bytes", len(data))
t = time.time(); tab = read_table("players.csv", data); t1 = time.time()
act, seen = read_players(tab); t2 = time.time()
print(f"read_table {t1-t:.1f}s, read_players {t2-t1:.1f}s, players {len(seen)}")
# changelog: 100k rows
rows = ["start,end,kind,scope,rollout_share,text"] + [f"2026-11-01,,release,all,,e{i}: x" for i in range(100_000)]
t = time.time()
try:
    read_changelog(read_table("changelog.csv", ("\n".join(rows) + "\n").encode()))
except InputError as e:
    print("100k-row changelog:", str(e)[:100], f"{time.time()-t:.1f}s")
# changelog: 30 events with the 131071-char cells
big = "x" * 131_000
rows = ["start,end,kind,scope,rollout_share,text"] + [f"2026-11-01,,release,all,{big},e{i}: {big}" for i in range(30)]
t = time.time(); ev = read_changelog(read_table("changelog.csv", ("\n".join(rows) + "\n").encode())); print("30 big events", len(ev), f"{time.time()-t:.2f}s")
