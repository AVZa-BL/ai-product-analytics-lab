import sys; sys.path.insert(0, ".")
import datetime as dt, tempfile
from pathlib import Path
import mk
from analyst_iv_diagnose import hypotheses, tables
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare

folder = Path(tempfile.mkdtemp(prefix="b-", dir=mk.TMP))
last = dt.date(2026, 11, 29); d7 = last - dt.timedelta(days=7); d14 = last - dt.timedelta(days=14)
old = "2026-02-01"
# base day: 4 old players active, no player is new; current day: 6 old active + 5 new
rows = [(f"O{i}", d14.isoformat(), old) for i in range(3)]
rows += [(f"O{i}", d7.isoformat(), old) for i in range(4)]
rows += [(f"O{i}", last.isoformat(), old) for i in range(6)]
rows += [(f"N{i}", last.isoformat(), last.isoformat()) for i in range(5)]
mk.wcsv(folder / "players.csv", ["player_id", "date", "first_seen"], rows)
vals = {d14: 3, d7: 4, last: 11}
brows = []
for k in range(60):
    day = last - dt.timedelta(days=59 - k)
    v = vals.get(day, 50 + k)
    brows += [(day.isoformat(), "iOS", v), (day.isoformat(), "(total)", v)]
mk.wcsv(folder / "breakdown.csv", ["period", "platform", "value"], brows)
(folder / "header.md").write_text(
    "metric: Daily active players\ndefinition: distinct players with at least one session on a UTC calendar day\n"
    f"current: {last}..{last}\nbase: {d7}..{d7}\nbasis: day_vs_week_earlier\naggregation: sum\n"
    f"as_of: {last + dt.timedelta(days=2)}\ntime_zone: UTC\n")
(folder / "brief.md").write_text(mk.BRIEF)
req = DiagnoseRequest(paths={"header": folder/"header.md", "breakdown": folder/"breakdown.csv", "players": folder/"players.csv"},
                      current="2026-11-29", base="2026-11-22", no_model=True, max_repairs=mk.DEFAULT_MAX_REPAIRS)
prep = prepare(req)
print("tie-out", [(c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
for e in prep.ledger:
    if family_of(e.location) == "lifecycle" and parse(e.location).keys.get("stat") in ("new_change_pct", "new_current", "new_previous"):
        print(repr(e.id), e.location.split("|", 2)[-1], repr(e.text), "withheld=", e.withheld)
print("\n".join(l for l in tables.lifecycle_table(prep.ledger) if "new" in l))
print([l for l in prep.ledger.render().splitlines() if "new change pct" in l])
print(hypotheses._read_new_players(prep.ledger, "all").state)
