import csv, datetime as dt, statistics
from collections import defaultdict
D=W="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/statistics-decomposition/data"
rows=[r for r in csv.DictReader(open(D+"/retention6w.csv")) if r["platform"]=="all"]
first=dt.date(2026,10,19)
wk=[]
for k in range(6):
    n=x=0
    for r in rows:
        d=dt.date.fromisoformat(r["cohort_start"])
        if first+dt.timedelta(7*k)<=d<first+dt.timedelta(7*k+7):
            n+=int(r["cohort_size"]); x+=int(r["retained"])
    wk.append((n,x,x/n))
print([ (a,b,round(c,4)) for a,b,c in wk])
rates=[c for _,_,c in wk]
ch=[rates[i+1]-rates[i] for i in range(5)]  # chronological changes; current is last
cur=ch[-1]; earlier=ch[:-1]
allc=ch
med=statistics.median(allc)
print("current",round(cur,4),"earlier",[round(c,4) for c in earlier],"min",round(min(earlier),4),"max",round(max(earlier),4),"median all",round(med,4))
print("beyond_all", all(abs(cur-med)>abs(h-med) for h in earlier))
