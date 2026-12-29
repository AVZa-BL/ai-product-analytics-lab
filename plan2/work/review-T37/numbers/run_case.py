import sys
from pathlib import Path
import harness

HERE = Path(__file__).parent
header = (HERE / "case44/header.md").read_text()
total = 0
alld = []
for name, ages in (("retention.csv", "1"), ("retention.csv", "1,7"), ("retention6w.csv", "1")):
    text = header.replace("retention.ages: 1", f"retention.ages: {ages}")
    for lag in (0, 1, 2):
        for model in ("calendar", "24h"):
            t = text.replace("retention.lag_days: 0", f"retention.lag_days: {lag}").replace(
                "retention.window_model: calendar", f"retention.window_model: {model}")
            tag = f"{name} ages={ages} lag={lag} {model}"
            diffs, n = harness.compare_all(tag, HERE / "case44" / name, t, events=[__import__('datetime').date(2026,11,19), __import__('datetime').date(2026,11,17), __import__('datetime').date(2026,11,26)])
            total += n
            alld += diffs
            print(tag, "checks", n, "differences", len(diffs))
print("TOTAL checks", total, "differences", len(alld))
for d in alld[:40]:
    print(d)
