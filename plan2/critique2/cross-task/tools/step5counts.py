import re
PLAN="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
L=open(PLAN).read().split("\n")
# table rows
tab={}
for l in L[115376:115520]:
    m=re.match(r"\| \[(T\d\d)\].*\| (\d[\d,]*) \| (\d[\d,]*) \| (\d+) \| (.*) \|$",l)
    if m: tab[m.group(1)]=(int(m.group(2).replace(",","")),int(m.group(3).replace(",","")),int(m.group(4)),m.group(5))
print(len(tab), sum(v[0] for v in tab.values()), sum(v[1] for v in tab.values()), sum(v[2] for v in tab.values()))
print("tasks with notrefused>0:", sum(1 for v in tab.values() if v[2]>0))
print("first 18 tasks sum", sum(v[0] for t,v in tab.items() if int(t[1:])<=17))
# step5 paragraphs
import pickle
tasks,infence=pickle.load(open("sections.pkl","rb"))
for t,(i,j) in tasks.items():
    if t=="T38": continue
    txt="\n".join(L[i:j])
    m=re.search(r"### Step 5.*?\n(.*?)### Step 6",txt,re.S)
    if not m: print(t,"no step5"); continue
    s=m.group(1)
    n=re.search(r"\*\*(\d[\d,]*) hand-made changes?\*\*",s)
    nr=re.search(r"(\d[\d,]*) (?:of them )?(?:was|were) (?:not refused|not caught)|Not refused|not refused",s)
    print(t, "step5 N=",n.group(1) if n else None, "table", tab.get(t)[:3] if t in tab else None, "|", re.sub(r"\s+"," ",s)[:0])
