import csv, datetime as dt
from fractions import Fraction as F
from collections import defaultdict
W="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/statistics-decomposition/data"
rows=list(csv.DictReader(open(W+"/breakdown.csv")))
cur=[dt.date(2026,11,23)+dt.timedelta(i) for i in range(7)]
base=[dt.date(2026,11,16)+dt.timedelta(i) for i in range(7)]
def agg(days):
    s=defaultdict(int)
    for r in rows:
        d=dt.date.fromisoformat(r["period"])
        if d in days:
            s[(r["platform"],r["country"])]+=int(r["value"])
    return s
a=agg(base); b=agg(cur)
tot_a=a[("(total)","(total)")]; tot_b=b[("(total)","(total)")]
print("total base sum",tot_a,"mean",F(tot_a,7),float(F(tot_a,7)),"cur",tot_b,float(F(tot_b,7)))
chg=F(tot_b,tot_a)-1
print("change", float(F(tot_b-tot_a,7)), "pct", float(chg*100))
cells=[k for k in a if "(total)" not in k]
def split(keyf,label):
    ga=defaultdict(int); gb=defaultdict(int)
    for k in cells:
        ga[keyf(k)]+=a[k]; gb[keyf(k)]+=b[k]
    T0=sum(ga.values()); T1=sum(gb.values()); delta=T1-T0
    gross=sum(abs(gb[k]-ga[k]) for k in ga)
    print("==",label,"T0",T0,"T1",T1,"delta",delta,"gross",gross,"net<gross_floor?",abs(delta)<F(1,10)*gross)
    for k in sorted(ga,key=lambda k:-abs(gb[k]-ga[k])):
        d=gb[k]-ga[k]
        print(f"  {k}: base {ga[k]/7:.1f} cur {gb[k]/7:.1f} chg {d/7:.2f} own% {100*d/ga[k]:.2f} contr_pp {100*d/T0:.3f} share {100*d/delta:.2f}% (floor? {abs(d)<F(1,10)*abs(delta)}) share_base {100*ga[k]/T0:.2f}")
split(lambda k:"platform="+k[0],"platform")
split(lambda k:"country="+k[1],"country")
split(lambda k:k,"crossed")
