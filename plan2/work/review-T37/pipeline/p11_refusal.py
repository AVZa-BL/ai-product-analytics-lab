import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p10_d7.py").read().split("for ages, asof in")[0])
for ages, asof in (("7,1", "2026-11-24"), ("7", "2026-11-18"), ("1", "2026-11-20")):
    f = edit(fb, "header", lambda t, a=ages, s=asof: headline(t, a, s))
    code, err, out, md, js, o = run(f)
    print("ages", ages, "as_of", asof, "exit", code, err.strip().replace(str(BASE), "<B>")[-250:])
    if md:
        print("   headings:", headings(md))
        for l in section(md, "## Questions"): print("   Q>", l[:300])
        print("   What moved:", [l[:200] for l in section(md,"## What moved") if l.startswith("| D1")])
    # DAU headline with the same
    f2 = edit(files("B"), "header", lambda t, s=asof, a=ages: t.replace("as_of: 2026-12-01", f"as_of: {s}").replace("retention.ages: 1", f"retention.ages: {a}"))
    code, err, out, md, js, o = run(f2)
    print("  DAU headline same header: exit", code, err.strip().replace(str(BASE), "<B>")[-200:])
    if md:
        for l in section(md, "## Questions"): print("   Q>", l[:300])
        print("   What moved:", [l[:200] for l in section(md,"## What moved") if l.startswith("| ")])
