import sys, json, copy
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from p14_replay import run, REPLAY, PROJ
from tests.rules_harness import _written, _TYPED
from pathlib import Path
rows = json.load(open(Path(PROJ, "tests/data/rules/contrast.json")))
row = next(r for r in rows if r["id"] == "D16-order" and r["fixture"] == "case")
print("prior", row["prior"])
cites = row["cites"]
context = []
for action, cause_kind, check, segment, *dropped in row["prior"]:
    if not dropped:
        context.append(_written(section="recommendations", kind="hypothesis", cites=cites, action=action, cause_kind=cause_kind, check=check, segment=segment, text="Read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."))
own = {key: row[key] for key in (*_TYPED, "text")}
own |= {"cites": cites, "expect": row["expect"]}
code, err, out, md = run(sys.argv[1], [*context, own])
print("exit", code, err.strip().splitlines()[-2:])
lines = md.splitlines()
if "## Recommendations" in lines:
    j = lines.index("## Recommendations")
    k = [i for i in range(j+1, len(lines)) if lines[i].startswith("## ")][0]
    for l in lines[j:k]:
        if not l.startswith("  - E"): print(l[:600])
