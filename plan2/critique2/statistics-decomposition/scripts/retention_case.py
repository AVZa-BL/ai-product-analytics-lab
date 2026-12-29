import csv, datetime as dt
from fractions import Fraction as F
from collections import defaultdict
D="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/statistics-decomposition/data"
rows=list(csv.DictReader(open(D+"/retention.csv")))
def win(first,days=7,age="1"):
    d0=dt.date.fromisoformat(first); ds={(d0+dt.timedelta(i)).isoformat() for i in range(days)}
    n=defaultdict(int); x=defaultdict(int)
    for r in rows:
        if r["age"]==age and r["cohort_start"] in ds:
            n[r["platform"]]+=int(r["cohort_size"]); x[r["platform"]]+=int(r["retained"]) if r["retained"]!="" else 0
    return n,x
nb,xb=win("2026-11-16"); nc,xc=win("2026-11-23")
for p in ("all","iOS","Android"):
    print(p,"base",nb[p],xb[p],round(100*xb[p]/nb[p],2),"cur",nc[p],xc[p],round(100*xc[p]/nc[p],2))
# mix/rate
segs=("iOS","Android")
w0={p:F(nb[p],nb["all"]) for p in segs}; w1={p:F(nc[p],nc["all"]) for p in segs}
r0={p:F(xb[p],nb[p]) for p in segs}; r1={p:F(xc[p],nc[p]) for p in segs}
rate=sum((w0[p]+w1[p])/2*(r1[p]-r0[p]) for p in segs); mix=sum((r0[p]+r1[p])/2*(w1[p]-w0[p]) for p in segs)
R0=F(xb["all"],nb["all"]); R1=F(xc["all"],nc["all"])
print("R0",float(R0*100),"R1",float(R1*100),"chg pp",float((R1-R0)*100),"rate",float(rate*100),"mix",float(mix*100),"sum",float((rate+mix)*100), "exact add", rate+mix==R1-R0)
for p in segs: print(p,"rate_change_pp",float((r1[p]-r0[p])*100),"rate term",float((w0[p]+w1[p])/2*(r1[p]-r0[p])*100),"w0",float(w0[p]),"w1",float(w1[p]))
# installs
print("installs iOS",nb["iOS"],nc["iOS"],100*(nc["iOS"]/nb["iOS"]-1),"all",100*(nc["all"]/nb["all"]-1),"Android",100*(nc["Android"]/nb["Android"]-1))
# D7 retention state at as_of 2026-12-01: last complete 11-30
r7=[r for r in rows if r["age"]=="7" and r["platform"]=="all"]
print([ (r["cohort_start"],r["retained"]) for r in r7])
