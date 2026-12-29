import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
import re
LOG = """start,end,kind,scope,rollout_share,text
2026-11-25,,release,platform=iOS,,iOS 4.0: inside the window
2026-11-23,,release,platform=Android,,Android 4.0: first day of the current window
2026-11-22,,release,platform=iOS,,iOS 3.9: last day of the base window
2026-11-29,,release,all,,Last day release
2026-11-24,2026-11-26,campaign,platform=iOS,,iOS promo
2026-11-20,,release,country=US,,US only release
2026-11-21,,release,platform=iOS;country=US,,iOS US release
2026-11-19,,incident,platform=Web,,Web outage
"""
def run_log(setname):
    f = files(setname)
    p = tmp() / "changelog.csv"; p.write_text(LOG)
    f = {**f, "changelog": p}
    code, err, out, md, js, o = run(f)
    print("=== set", setname, "exit", code, err.strip().replace(str(BASE),"<B>")[-200:])
    if md is None: return
    for l in section(md, "## What coincides")[:14]:
        if l.startswith("| ev") or l.startswith("| event"): print("  ", l[:290])
    for l in md.splitlines():
        if "gate.state" in l and l.startswith("ev"): print("  ", l[:200])
    print("   blockers:", [l[:120] for l in section(md, "## Not shown") if l.startswith("- contrast") or l.startswith("- new_players") or l.startswith("- onset")])
    print("   contrast table:", [l[:200] for l in section(md,"## Retention") if l.startswith("| ev")])
    # line 6 of each gate
    cur = None
    for l in md.splitlines():
        if re.match(r"ev\d .*gate\.state", l): cur = l.split()[0]
        if l.startswith("  6 ") and cur: print("  ", cur, l[:230]); 
for s in ("B","C"): run_log(s)
