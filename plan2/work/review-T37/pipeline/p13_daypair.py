import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
def nowin(t): 
    kept = [l for l in t.splitlines() if not l.startswith(("current:", "base:"))]
    return "\n".join(kept).replace("basis: week_over_week", "basis: day_vs_week_earlier") + "\n"
for sname in ("B", "C"):
    f = edit(files(sname), "header", nowin)
    res = info(f"day pair + retention table set {sname}", run(f, "--current", "2026-11-29", "--base", "2026-11-22"), ("## What moved", "## Retention", "## Installs"))
    code, err, out, md, js, o = res
    if md:
        print("   gates:", [l[l.index('gate.state'):][:100] for l in md.splitlines() if l.startswith("ev") and "gate.state" in l][:6])
        print("   data checks:", [l[:200] for l in section(md,"## Data checks") if l.startswith("| ") and "passed" not in l[:40]])
# day pair with weekly cohort table
exec(open(BASE/"p07_weekly.py").read().split("f = {**C")[0].split("from datetime import date, timedelta")[1] if False else "")
