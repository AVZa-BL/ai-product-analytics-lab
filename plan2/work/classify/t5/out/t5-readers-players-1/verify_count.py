import analyst_iv_diagnose.readers.players as P
from analyst_iv_diagnose.readers.table import read_table
n = [0]; o = P.parse_day
def c(t): n[0] += 1; return o(t)
P.parse_day = c
P.read_players(read_table("p.csv", b"player_id,date,first_seen\na,2026-11-01,2026-10-01\nb,2026-11-01,2026-10-01\nc,2026-11-01,2026-10-01\n"))
print("parse_day calls", n[0])
