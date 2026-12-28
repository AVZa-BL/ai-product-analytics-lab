import datetime as dt, tempfile
from pathlib import Path
import gen, gen_life, harness
from analyst_iv_diagnose import tables, hypotheses
from analyst_iv_diagnose.locations import family_of
folder = Path(tempfile.mkdtemp(prefix="bl-", dir=gen_life.TMP))
last = dt.date(2026, 11, 29); d7 = last - dt.timedelta(days=7); d14 = last - dt.timedelta(days=14)
rows = [("Old1", d14.isoformat(), "2026-01-01"), ("Old1", d7.isoformat(), "2026-01-01"), ("Old1", last.isoformat(), "2026-01-01"),
        ("New1", last.isoformat(), last.isoformat()), ("New2", last.isoformat(), last.isoformat())]
gen.write_csv(folder / "players.csv", ["player_id", "date", "first_seen"], rows)
vals = {d14: 1, d7: 1, last: 3}
brows = []
for k in range(60):
    day = last - dt.timedelta(days=59 - k)
    v = vals.get(day, 100 + k)
    brows += [(day.isoformat(), "iOS", v), (day.isoformat(), "(total)", v)]
gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], brows)
(folder / "header.md").write_text(gen.header_text((last, last), (d7, d7), agg="sum", basis="day_vs_week_earlier"))
prep = harness.run(folder, roles=("header", "breakdown", "players"), current="2026-11-29", base="2026-11-22")
print("tie-out", [(c.state, c.reason) for c in prep.computed.checks if c.name == "players_tie_out"])
for e in prep.ledger:
    if family_of(e.location) == "lifecycle" and "new_change_pct" in e.location:
        print(repr(e.id), e.location, repr(e.text), "withheld=", e.withheld)
print("\n".join(l for l in tables.lifecycle_table(prep.ledger) if "new change" in l or "statistic" in l))
print(hypotheses._read_new_players(prep.ledger, "all"))
print([b.code for b in prep.gates.blockers])
print([l for l in prep.ledger.render().splitlines() if l.startswith("E101") or l.startswith("E100") or l.startswith("E102")])
print([l for l in prep.ledger.render().splitlines() if "withheld" in l][:3])
