import sys,re
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
a,b=int(sys.argv[1]),int(sys.argv[2])
maxshow=int(sys.argv[3]) if len(sys.argv)>3 else 6
lines=open(P,encoding='utf8').read().split('\n')
out=[];i=a-1
while i<b:
    l=lines[i]
    m=re.match(r'^(`{3,})(.*)$',l)
    if m:
        fence=m.group(1); info=m.group(2)
        j=i+1
        while j<len(lines) and lines[j].rstrip()!=fence: j+=1
        body=lines[i+1:j]
        out.append(f"{i+1}: [{info} block, {len(body)} lines]")
        for k in body[:maxshow]:
            out.append("    | "+k[:300])
        if len(body)>maxshow: out.append("    | ...")
        i=j+1
        continue
    out.append(f"{i+1}: {l}")
    i+=1
print('\n'.join(out))
