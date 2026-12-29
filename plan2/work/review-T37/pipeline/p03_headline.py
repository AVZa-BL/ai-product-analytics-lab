import sys, re
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *

RET = "D1 retention of installs"
def headline(text, ages=None):
    t = "headline: retention\n" + text.replace("metric: Daily active players", f"metric: {RET}")
    if ages is not None:
        lines = [l for l in t.splitlines() if not l.startswith("retention.ages")]
        if ages: lines.append(f"retention.ages: {ages}")
        t = "\n".join(lines) + "\n"
    return t

def show(label, res, md_parts=()):
    code, err, out, md, js, o = res
    print("=== ", label, "exit", code)
    print("   stderr:", err.strip().replace(str(BASE), "<B>")[-300:])
    if md:
        print("   headings:", headings(md))
        print("   status:", [l for l in md.splitlines() if l.startswith("- status") or l.startswith("- run")])
        for t in md_parts:
            print("  ", t); print("\n".join("     "+l[:250] for l in section(md, t)))
    return md

for setname in ("B","C"):
    f = {r:p for r,p in files(setname).items() if r not in ("breakdown","players")}
    for ages in (None, "1", "1,7", ""):
        # ages None = keep header's own ("1"); "" = remove key (default 1,7,30)
        f2 = edit(f, "header", lambda t, a=ages: headline(t, a))
        res = run(f2)
        md = show(f"retention headline set {setname} ages={ages!r}", res, ("## What moved", "## Retention"))
        if md and ages in (None,"1,7") and setname=="B":
            print("\n".join(l[:250] for l in md.splitlines() if "gate.state" in l or l.startswith("- ")  and "Not shown" in l))
            print("\n".join(l[:200] for l in section(md,"## Not shown")))
            print("\n".join(l[:200] for l in section(md,"## Data checks")))
