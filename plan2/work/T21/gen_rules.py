import json, sys
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
KEYS = ("id","ok","why","section","kind","text","cites","metric","windows","segment","event","age",
        "cause_kind","predicts","check","action","expect","fixture","others","prior")
ex = json.load(open(f"{P}/ground/oracle-reuse/data/examples.json"))
rows = [{k: ex[i - 1][k] for k in KEYS} for i in (100, 101, 102, 105, 106, 113, 114)]
out = f"{P}/sandbox2/analyst-iv-diagnose/tests/data/rules/claims_b.json"
open(out, "w").write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print(len(rows), [ (r["id"], r["ok"]) for r in rows])
