import json
T = json.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-ex-A/tables.json"))
n = 0
for t in T:
    if t["header"][-2:] != ["Pass", "Fail"]:
        continue
    for r in t["rows"]:
        for kind, cell in (("P", r["cells"][-2]), ("F", r["cells"][-1])):
            for k, it in enumerate(cell.split("<br>")):
                n += 1
                print(f"{n:3d} L{r['line']} {r['cells'][0]} {kind}{k+1}: {it}")
