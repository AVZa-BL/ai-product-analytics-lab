import re, pickle
PLAN="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(PLAN).read().split("\n")
blocks=pickle.load(open("blocks.pkl","rb"))
# mark lines that are inside fenced blocks
infence=[False]*len(lines)
for b in blocks:
    for k in range(b["line"]-1, b["end"]): infence[k]=True
# task ranges
heads=[(i,l) for i,l in enumerate(lines) if l.startswith("## ") and not infence[i]]
tasks={}
for n,(i,l) in enumerate(heads):
    m=re.match(r"^## (?:Manual task|Task) (T\d\d)",l)
    if m:
        j=heads[n+1][0] if n+1<len(heads) else len(lines)
        tasks[m.group(1)]=(i,j)
pickle.dump((tasks,infence),open("sections.pkl","wb"))
# prose per task = lines not in fence
import os
os.makedirs("prose",exist_ok=True)
for t,(i,j) in tasks.items():
    out=[f"{k+1}: {lines[k]}" for k in range(i,j) if not infence[k]]
    open(f"prose/{t}.txt","w").write("\n".join(out)+"\n")
    print(t,i+1,j,len(out))
