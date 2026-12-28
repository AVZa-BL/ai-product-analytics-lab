import sys, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/numbers")
from pathlib import Path
from tests.case_data import case_files
import cmp, ref, harness, life
import datetime as dt
for seed in (1, 2, 3, 5, 7):
    src = Path(case_files(seed))
    dst = Path(f"seed{seed}"); dst.mkdir(exist_ok=True)
    for f in src.iterdir():
        if f.is_file(): shutil.copy(f, dst / f.name)
    r, prep, diffs, n = cmp.compare(dst, roles=("header", "breakdown", "brief", "changelog"))
    print("seed", seed, "pos", r["pos"], "onsets", {k: str(v) for k, v in r["onsets"].items()}, "comparisons", n, "diffs", diffs[:3])
    # day pair lifecycle
    txt = (dst / "header.md").read_text()
    kept = [l for l in txt.splitlines() if not l.startswith(("current:", "base:"))]
    dp = Path(f"seed{seed}_dp"); dp.mkdir(exist_ok=True)
    (dp / "header.md").write_text("\n".join(kept).replace("basis: week_over_week", "basis: day_vs_week_earlier") + "\n")
    for f in ("breakdown.csv", "brief.md", "changelog.csv", "players.csv"):
        shutil.copy(dst / f, dp / f)
    prep = harness.run(dp, roles=("header", "breakdown", "brief", "changelog", "players"), current="2026-11-29", base="2026-11-22")
    out, n2, rl = life.compare_life(dp, prep, (dt.date(2026, 11, 29),) * 2, (dt.date(2026, 11, 22),) * 2)
    print("   lifecycle comparisons", n2, "diffs", out[:3], "tie-out", [c.state for c in prep.computed.checks if c.name == "players_tie_out"], "W1", rl["W1"]["new"], rl["W1"]["churned"])
