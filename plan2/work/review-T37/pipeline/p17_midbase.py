import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
C = files("C")
rs = rows(CASE / "retention6w.csv")
head, body = rs[0], rs[1:]
for start in ("2026-11-18", "2026-11-12"):
    kept = [r for r in body if r[0] >= start]
    f = {**C, "retention": write_rows([head, *kept])}
    code, err, out, md, js, o = run(f)
    print("== start", start, "exit", code)
    for l in section(md, "## Data checks"):
        if l.startswith("| missing") or l.startswith("| parts") or l.startswith("| partial"): print("  ", l[:230])
    print("   What moved:", [l[:120] for l in section(md,"## What moved") if l.startswith("| Daily") or l.startswith("| D1")])
    print("   not shown:", [l[:200] for l in section(md,"## Not shown") if l.startswith("- check_failed") or l.startswith("- segment_sum")])
