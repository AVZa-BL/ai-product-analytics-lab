import sys, json, copy
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from p14_replay import run, REPLAY, PROJ
from pathlib import Path
rows = json.load(open(Path(PROJ, "tests/data/rules/contrast.json")))
row = next(r for r in rows if r["id"] == "D16-order" and r["fixture"] == "case")
own = {k: v for k, v in row.items() if k not in ("id", "ok", "why", "fixture", "others", "prior")}
base = copy.deepcopy(REPLAY["draft"][0]["sentences"])
code, err, out, md = run("B", [base[-2], own])
print("exit", code, err.strip().splitlines()[-1][:120])
lines = md.splitlines()
j = lines.index("## Recommendations")
k = [i for i in range(j+1, len(lines)) if lines[i].startswith("## ")][0]
for l in lines[j:k]:
    if not l.startswith("  - E"): print(l[:700])
