import sys, datetime as dt
from pathlib import Path
import life, harness, ref

folder = Path(sys.argv[1])
# day pair header: drop the windows
txt = folder.joinpath("header.md").read_text()
kept = [l for l in txt.splitlines() if not l.startswith(("current:", "base:"))]
dp = Path(str(folder) + "_dp"); dp.mkdir(exist_ok=True)
(dp / "header.md").write_text("\n".join(kept).replace("basis: week_over_week", "basis: day_vs_week_earlier") + "\n")
for f in ("breakdown.csv", "brief.md", "changelog.csv", "players.csv"):
    (dp / f).write_bytes((folder / f).read_bytes())
prep = harness.run(dp, roles=("header", "breakdown", "brief", "changelog", "players"), current="2026-11-29", base="2026-11-22")
print("questions", prep.questions)
cur = (dt.date(2026, 11, 29),) * 2; base = (dt.date(2026, 11, 22),) * 2
out, n, r = life.compare_life(dp, prep, cur, base)
print("ref", r)
print("comparisons", n, "diffs", out)
print([ (c.name, c.state, c.reason) for c in prep.computed.checks])
