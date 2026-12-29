import re
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
# task ranges
heads=[(i,l) for i,l in enumerate(lines) if re.match(r"^## (Task|Manual task) T\d\d",l)]
ends=[i for i,l in enumerate(lines) if l.startswith("## ")]
def rng(t):
    for k,(i,l) in enumerate(heads):
        if f" {t} " in l[:20]+" ":
            nxt=min(e for e in ends if e>i)
            return i,nxt
for t in ["T%02d"%n for n in range(13,26)]:
    a,b=rng(t)
    files=[]
    for i in range(a,b):
        m=re.match(r"^<!-- (file|patch): (\S+) -->",lines[i])
        if m: files.append(m.group(2))
    uniq=sorted(set(files))
    add=[]
    # find step 6 git add lines
    for i in range(a,b):
        if lines[i].strip().startswith("git add"):
            j=i
            txt=lines[j]
            while txt.rstrip().endswith("\\"):
                j+=1; txt+=lines[j]
            add=txt.replace("git add","").replace("&&","").split()
    addset=set(add)
    print(t,"blocks",len(files),"unique",len(uniq),"add",len(addset),"missing_from_add",sorted(set(uniq)-addset),"extra_in_add",sorted(addset-set(uniq)))
    dup=[f for f in uniq if files.count(f)>1]
    if dup: print("   quoted twice within task:",dup)
