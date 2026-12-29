import re,sys
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
a,b=int(sys.argv[1]),int(sys.argv[2])
fence=None
out=[]
for n in range(a-1,b):
    l=lines[n]
    m=re.match(r"^(`{3,})(.*)$",l)
    if fence is None:
        if m:
            fence=len(m.group(1)); out.append(f"{n+1}: [fence {m.group(2)}]")
            continue
        out.append(f"{n+1}: {l}")
    else:
        s=l.strip()
        if s and set(s)=={"`"} and len(s)>=fence and l[0]=="`":
            fence=None
for o in out: print(o)
