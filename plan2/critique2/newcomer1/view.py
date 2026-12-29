import sys,re
p="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
a,b=int(sys.argv[1]),int(sys.argv[2])
head=int(sys.argv[3]) if len(sys.argv)>3 else 6
W=int(sys.argv[4]) if len(sys.argv)>4 else 2500
L=open(p,encoding="utf-8").read().split("\n")
i=a-1
FENCE=re.compile(r"^(`{3,})(.*)$")
while i<b:
    line=L[i]
    m=FENCE.match(line)
    if m:
        n=len(m.group(1))
        j=i+1
        while j<len(L) and not (set(L[j].strip())=={"`"} and len(L[j].strip())>=n and L[j][0]=="`"): j+=1
        body=L[i+1:j]
        marker=L[i-1] if i>0 else ""
        print(f"{i+1}: [{marker[:100]}] FENCE {m.group(2)!r} {len(body)} lines")
        for k,x in enumerate(body[:head]): print("   |"+x[:200])
        if len(body)>head: print("   | ... (%d more)"%(len(body)-head))
        i=j+1
        continue
    print(f"{i+1}: {line[:W]}")
    i+=1
