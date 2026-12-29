import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
B = files("B")
RET = "D1 retention of installs"
def headline(text, ages, asof=None):
    t = "headline: retention\n" + text.replace("metric: Daily active players", f"metric: {RET}")
    lines = [l for l in t.splitlines() if not l.startswith("retention.ages")]
    lines.append(f"retention.ages: {ages}")
    t = "\n".join(lines) + "\n"
    if asof: t = t.replace("as_of: 2026-12-01", f"as_of: {asof}")
    return t
fb = {r:p for r,p in B.items() if r not in ("breakdown","players")}
for ages, asof in (("7,1", None), ("7,1", "2026-12-03"), ("7,1", "2026-12-08"), ("1,7", "2026-12-08")):
    f = edit(fb, "header", lambda t, a=ages, s=asof: headline(t, a, s))
    res = info(f"headline ages {ages} as_of {asof}", run(f), ("## Questions", "## What moved", "## Retention"))
    code, err, out, md, js, o = res
    if md:
        print("   headings:", headings(md))
        print("   status:", [l for l in md.splitlines() if l.startswith("- status")], "data checks:", [l[:230] for l in section(md,"## Data checks") if "partial" in l or "parts" in l or "rows" in l])
