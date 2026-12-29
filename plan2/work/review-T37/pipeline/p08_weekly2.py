import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p07_weekly.py").read().split("f = {**C")[0])
RET = "D1 retention of installs"
def headline(text):
    return "headline: retention\n" + text.replace("metric: Daily active players", f"metric: {RET}")
later = lambda t: t.replace("as_of: 2026-12-01", "as_of: 2026-12-20")
w6 = weekly(body, "week")
f = {**C, "retention": write_rows([head, *w6])}
f = edit(f, "header", later)
res = info("weekly cohorts, as_of later, DAU headline set C", run(f), ("## Retention", "## Installs"))
code, err, out, md, js, o = res
print("   range rows:", [l[:200] for l in section(md,"## Outside the usual range?") if "retention" in l])
print("   gates:", [l[l.index('gate.state'):][:110] for l in md.splitlines() if "gate.state" in l][:8])
print("   Where retention:", [l[:200] for l in section(md,"## Where") if "retention" in l.lower() or "platform |" in l])
# retention headline
fh = {r:p for r,p in f.items() if r not in ("breakdown","players")}
fh = edit(fh, "header", headline)
res = info("weekly cohorts retention headline", run(fh), ("## What moved", "## Retention"))
code, err, out, md, js, o = res
print("   range:", [l[:230] for l in section(md,"## Outside the usual range?")])
print("   Where:", [l[:230] for l in section(md,"## Where")])
