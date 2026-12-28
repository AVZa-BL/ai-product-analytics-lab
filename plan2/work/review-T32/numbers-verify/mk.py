"""Own scenario builder for the verify probes."""
import csv, datetime as dt, tempfile
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

TMP = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers-verify/tmp")
D = dt.timedelta

def wcsv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def header(cur, base, agg="mean"):
    return ("metric: Daily active players\n"
            "definition: distinct players with at least one session on a UTC calendar day\n"
            f"current: {cur[0]}..{cur[1]}\nbase: {base[0]}..{base[1]}\nbasis: week_over_week\n"
            f"aggregation: {agg}\nas_of: {cur[1] + D(days=2)}\ntime_zone: UTC\n")

BRIEF = "# DAU change\n\nDaily active players changed week over week. What moved, is it real, and what should we check next?\n"

def scenario(levels, events, last=dt.date(2026, 11, 29), hist=70, agg="mean", players=None):
    folder = Path(tempfile.mkdtemp(prefix="v-", dir=TMP))
    cur = (last - D(days=6), last); base = (cur[0] - D(days=7), cur[0] - D(days=1))
    rows = []
    for i in range(hist):
        day = last - D(days=hist - 1 - i)
        for p, (a, b) in levels.items():
            rows.append((day.isoformat(), p, a if day < cur[0] else b))
    wcsv(folder / "breakdown.csv", ["period", "platform", "value"], rows)
    (folder / "header.md").write_text(header(cur, base, agg))
    (folder / "brief.md").write_text(BRIEF)
    wcsv(folder / "changelog.csv", ["start", "end", "kind", "scope", "rollout_share", "text"], events)
    return folder, cur, base

def run(folder, roles=("header", "breakdown", "brief", "changelog")):
    files = {"header": "header.md", "breakdown": "breakdown.csv", "brief": "brief.md",
             "changelog": "changelog.csv", "players": "players.csv"}
    req = DiagnoseRequest(paths={r: folder / files[r] for r in roles if (folder / files[r]).exists()},
                          current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    return prepare(req)
