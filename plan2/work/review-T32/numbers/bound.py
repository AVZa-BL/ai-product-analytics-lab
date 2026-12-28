"""Boundary scenarios: constant series per platform, so that the window deltas are exact."""
import datetime as dt, tempfile, sys
from pathlib import Path
from fractions import Fraction as F
import gen, harness, ref
from analyst_iv_diagnose import events as E, tables
from analyst_iv_diagnose.readers.changelog import read_changelog
from analyst_iv_diagnose.rank import OnsetResult

TMP = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers/tmp")

def scenario(levels, agg="mean", scopes=("platform=iOS",), last=dt.date(2026, 11, 29), hist=84, step_day=None):
    """levels: {platform: (before, after)}; the value changes on the first day of the current window (or step_day)."""
    folder = Path(tempfile.mkdtemp(prefix="bd-", dir=TMP))
    cur = (last - dt.timedelta(days=6), last)
    base = (cur[0] - dt.timedelta(days=7), cur[0] - dt.timedelta(days=1))
    step = step_day or cur[0]
    rows = []
    for i in range(hist):
        day = last - dt.timedelta(days=hist - 1 - i)
        for p, (a, b) in levels.items():
            rows.append((day.isoformat(), p, a if day < step else b))
    gen.write_csv(folder / "breakdown.csv", ["period", "platform", "value"], rows)
    (folder / "header.md").write_text(gen.header_text(cur, base, agg=agg))
    ev = [(base[0].isoformat(), "", "release", s, "", f"E{i}: x") for i, s in enumerate(scopes, 1)]
    gen.write_csv(folder / "changelog.csv", ["start", "end", "kind", "scope", "rollout_share", "text"], ev)
    return folder

def show(folder, label):
    prep = harness.run(folder)
    print("==", label, "questions:", prep.questions)
    for ev in ("ev1",):
        for st in ("scope_moved", "scope_share", "scope_share_base", "onset", "in_window"):
            seg = "platform=iOS"
            print("  ", st, repr(harness.get(prep, "relation", ev=ev, stat=st)))
    return prep

if __name__ == "__main__":
    # per-day deltas: mean aggregation -> delta of window mean = per-day delta
    cases = {
        "share exactly 10% (fall)":      {"iOS": (1000, 990), "Android": (1000, 910)},     # d_i -10, d_o -90
        "share 9% (fall)":               {"iOS": (1000, 991), "Android": (1000, 909)},
        "share exactly 10% (rise)":      {"iOS": (1000, 1010), "Android": (1000, 1090)},
        "gross edge: |d| == 0.1 gross":  {"iOS": (1000, 1055), "Android": (1000, 955)},   # delta 10, gross 100
        "gross just under":              {"iOS": (1000, 1056), "Android": (1000, 954)},   # delta 2? 
        "delta 9 gross 101":             {"iOS": (1000, 1055), "Android": (1000, 954)},   # d_i 55, d_o -46 -> delta 9
        "delta 0":                       {"iOS": (1000, 1050), "Android": (1000, 950)},
        "scope moved against":           {"iOS": (1000, 1100), "Android": (1000, 500)},
    }
    for name, lv in cases.items():
        lv = {k: v for k, v in lv.items()}
        folder = scenario(lv)
        show(folder, name)
