import sys; sys.path.insert(0, ".")
import csv, datetime as dt, tempfile
from pathlib import Path
import mk
from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.locations import family_of, parse
from fractions import Fraction as F

def build(n_prev, n_cur):
    folder = Path(tempfile.mkdtemp(prefix="p-", dir=mk.TMP))
    last = dt.date(2026, 11, 29); d7 = last - dt.timedelta(days=7); d14 = last - dt.timedelta(days=14)
    rows = [(f"A{i}", d7.isoformat(), d7.isoformat()) for i in range(n_prev)]
    rows += [(f"B{i}", last.isoformat(), last.isoformat()) for i in range(n_cur)]
    rows.append(("Z", d14.isoformat(), "2026-01-01"))
    mk.wcsv(folder / "players.csv", ["player_id", "date", "first_seen"], rows)
    brows = []
    for k in range(60):
        day = last - dt.timedelta(days=59 - k)
        v = n_cur if day == last else n_prev if day == d7 else 1 if day == d14 else 30000 + k
        brows += [(day.isoformat(), "iOS", v), (day.isoformat(), "(total)", v)]
    mk.wcsv(folder / "breakdown.csv", ["period", "platform", "value"], brows)
    h = ("metric: Daily active players\ndefinition: distinct players with at least one session on a UTC calendar day\n"
         f"current: {last}..{last}\nbase: {d7}..{d7}\nbasis: day_vs_week_earlier\naggregation: sum\n"
         f"as_of: {last + dt.timedelta(days=2)}\ntime_zone: UTC\n")
    (folder / "header.md").write_text(h)
    (folder / "brief.md").write_text(mk.BRIEF)
    return folder

from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
for n_prev, n_cur in ((36000, 32401), (36000, 32400), (36000, 32402), (36000, 32399)):
    folder = build(n_prev, n_cur)
    req = DiagnoseRequest(paths={"header": folder/"header.md", "breakdown": folder/"breakdown.csv", "players": folder/"players.csv"},
                          current="2026-11-29", base="2026-11-22", no_model=True, max_repairs=mk.DEFAULT_MAX_REPAIRS)
    prep = prepare(req)
    ent = [e for e in prep.ledger if family_of(e.location) == "lifecycle" and parse(e.location).keys.get("stat") == "new_change_pct" and parse(e.location).keys.get("win") == "W1" and parse(e.location).keys.get("seg") == "all"]
    print(n_prev, n_cur, "tie:", [c.state for c in prep.computed.checks if c.name == "players_tie_out"],
          "entry:", [(e.text, e.withheld) for e in ent], "unrounded:", float(F(n_cur - n_prev, n_prev) * 100))
    f = hypotheses._read_new_players(prep.ledger, "all")
    print("   fit:", f.state, "|", f.detail or f.unread)
