import json
T = json.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-ex-A/tables.json"))
tot = 0; rows = 0; per = {}
for t in T:
    if t["header"][-2:] != ["Pass", "Fail"]:
        continue
    for r in t["rows"]:
        rows += 1
        p, f = r["cells"][-2], r["cells"][-1]
        np_, nf = len(p.split("<br>")), len(f.split("<br>"))
        tot += np_ + nf
        per.setdefault(t["section"], [0, 0, 0])
        per[t["section"]][0] += 1; per[t["section"]][1] += np_; per[t["section"]][2] += nf
        print(t["section"], r["line"], r["cells"][0], np_, nf)
print(rows, tot, per)
