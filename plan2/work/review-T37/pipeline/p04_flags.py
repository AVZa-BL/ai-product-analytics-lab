import sys, re
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *
exec(open(BASE/"p03_headline.py").read().split("def show")[0].split("from probe_lib import *")[1])

def short(res):
    code, err, out, md, js, o = res
    return code, err.strip().replace(str(BASE), "<B>")[-260:], out, (o/"diagnosis.md").exists(), (o/"diagnosis.json").exists()

B = files("B")
# 1. --breakdown with a retention headline
f = edit(B, "header", lambda t: headline(t))
print("breakdown+retention headline:", short(run(f)))
# 2. retention headline without --retention
f2 = {r:p for r,p in f.items() if r not in ("retention","breakdown")}
print("retention headline, no retention file:", short(run(f2)))
# 3. --retention absent while header has retention keys, headline breakdown
f3 = {r:p for r,p in B.items() if r != "retention"}
print("headline breakdown, header retention keys, no retention file:", short(run(f3)))
# 4. retention file but header has no retention keys
f4 = edit(B, "header", lambda t: "\n".join(l for l in t.splitlines() if not l.startswith("retention.")) + "\n")
print("retention file, header with no retention keys:", short(run(f4)))
# 5. no-model + replay
rp = tmp() / "r.json"; rp.write_text('{"mapping": [], "draft": []}')
print("no-model+replay:", short(run(B, replay=rp)))
# 6. replay without no-model on a replay that is empty: exit 4
print("replay empty:", short(run(B, replay=rp, no_model=False)))
# 7. A headline: retention with set A (no retention file)
print("headline retention on set A:", short(run(edit(files("A"), "header", lambda t: headline(t)))))
# 8. needs_answers
print("windows missing:", short(run(edit(B, "header", lambda t: "\n".join(l for l in t.splitlines() if not l.startswith(("current:", "base:"))) + "\n"))))
# 9. headline retention + needs answer: remove retention.metric key only
f9 = edit({r:p for r,p in B.items() if r not in ("breakdown","players")}, "header", lambda t: headline("\n".join(l for l in t.splitlines() if not l.startswith("retention.metric")) + "\n"))
print("retention headline w/o retention.metric:", short(run(f9)))
