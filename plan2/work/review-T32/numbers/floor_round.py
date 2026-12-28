import datetime as dt, tempfile
from pathlib import Path
import gen, gen_life, harness
from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.computed_table import number_fact

TMP = gen_life.TMP
def build(n_prev, n_cur):
    folder = Path(tempfile.mkdtemp(prefix="fl-", dir=TMP))
    last = dt.date(2026, 11, 29); d7 = last - dt.timedelta(days=7); d14 = last - dt.timedelta(days=14)
    rows = []
    for i in range(n_prev): rows.append((f"A{i}", d7.isoformat(), d7.isoformat()))          # new on d-7
    for i in range(n_cur): rows.append((f"B{i}", last.isoformat(), last.isoformat()))       # new on d
    rows.append(("Z", d14.isoformat(), "2026-01-01"))
    gen.write_csv(folder / "players.csv", ["player_id", "date", "first_seen"], rows)
    # breakdown: totals tie to the file; headline falls
    brows = []
    for k in range(60):
        day = last - dt.timedelta(days=59 - k)
        if day == last: v = n_cur
        elif day == d7: v = n_prev
        elif day == d14: v = 1
        else: v = 30000 + k
        brows.append((day.isoformat(), "iOS", v)); brows.append((day.isoformat(), "(total)", v))
    gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], brows)
    (folder / "header.md").write_text(gen.header_text((last, last), (d7, d7), agg="sum", basis="day_vs_week_earlier"))
    return folder

if __name__ == "__main__":
  for n_prev, n_cur in ((25000, 22501), (25000, 22500), (25000, 22502)):
      folder = build(n_prev, n_cur)
      prep = harness.run(folder, roles=("header", "breakdown", "players"), current="2026-11-29", base="2026-11-22")
      print(n_prev, n_cur, "tie-out:", [c.state for c in prep.computed.checks if c.name == "players_tie_out"],
            "new_change_pct entry:", harness.get(prep, "lifecycle", win="W1", stat="new_change_pct"),
            "unrounded %:", float((n_cur - n_prev) / n_prev * 100))
      print("   fit:", hypotheses._read_new_players(prep.ledger, "all"))
