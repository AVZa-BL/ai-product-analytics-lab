import re,json,collections
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
want=["evidence","figures","claims_a","claims_b","binding","gates"]
found={}
for i,l in enumerate(lines[:52393]):
    m=re.match(r"^<!-- file: analyst-iv-diagnose/tests/data/rules/(\w+)\.json -->",l)
    if m and m.group(1) in want:
        j=i+2; txt=[]
        fence=re.match(r"^(`{3,})",lines[i+1]).group(1)
        while not (lines[j].strip()==fence): txt.append(lines[j]); j+=1
        found[m.group(1)]=json.loads("\n".join(txt))
tot=0
for k in want:
    rows=found[k]
    bat=[r for r in rows if r.get("battery")]
    ok=sum(1 for r in rows if r["ok"])
    print(k,len(rows),"pass",ok,"fail",len(rows)-ok,"battery",len(bat),[r.get("battery") for r in bat])
    tot+=len(rows)
print("total",tot)
for k in want:
    print(k,collections.Counter(r["id"] for r in found[k]))
