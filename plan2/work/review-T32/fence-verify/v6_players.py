import csv, io
from common import *
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.quality import run_checks  # noqa

hdr = "player_id,date,first_seen\n"
for label, body in [("empty id", ",2026-11-23,2026-11-01\nQ9,2026-11-23,2026-11-01\n"),
                    ("first_seen after the day", "Q9,2026-11-23,2026-11-30\n")]:
    try:
        act, seen = read_players(read_table("players.csv", (hdr+body).encode()))
        print(f"[{label}] OK", {str(k): sorted(v) for k, v in act.items()}, {k: str(v) for k, v in seen.items()})
    except InputError as e:
        print(f"[{label}] InputError", str(e)[:200])

# End to end: base case with (a) 3 extra rows of empty id on the current week (b) 40 players' first_seen moved to after their row date
def with_players(label, mutate, roles=("header","brief","breakdown","changelog","players")):
    d = workdir("v6")
    lines = (d/"players.csv").read_text().splitlines()
    lines = mutate(lines)
    (d/"players.csv").write_text("\n".join(lines)+"\n")
    p = prepare(request(d, roles=roles))
    if p.gates is None:
        print(f"[{label}] questions:", [str(q)[:300] for q in p.questions][:2]); return
    tie = p.checks.players_tie_out if hasattr(p.checks, "players_tie_out") else None
    print(f"[{label}] tie_out:", getattr(tie, "status", tie) if tie is not None else [c for c in dir(p.checks) if "tie" in c or "player" in c])
    lc = p.computed.lifecycle
    if lc: 
        for t in lc: print("   ", t.win, "new", t.new, "retained", t.retained, "resurrected", t.resurrected, "churned", t.churned, "identities", t.identities)
    else: print("    lifecycle None")
    print("    blockers:", [b for b in getattr(p.gates, "blockers", [])][:4] if hasattr(p.gates,'blockers') else '')

with_players("baseline", lambda L: L)
