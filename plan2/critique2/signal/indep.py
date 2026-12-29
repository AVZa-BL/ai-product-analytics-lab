import csv, datetime as dt, statistics
from fractions import Fraction as F
D=dt.date
rows=list(csv.DictReader(open('data/breakdown.csv')))
tot={}; seg={}
for r in rows:
    d=D.fromisoformat(r['period'])
    if r['platform']=='(total)': tot[d]=int(r['value'])
    elif True:
        pass
ios={}
for r in rows:
    d=D.fromisoformat(r['period'])
    if r['platform']=='iOS': ios[d]=ios.get(d,0)+int(r['value'])
and_={}
for r in rows:
    d=D.fromisoformat(r['period'])
    if r['platform']=='Android': and_[d]=and_.get(d,0)+int(r['value'])
cur=D(2026,11,23); last=D(2026,11,29)
def wk(series, end):
    return sum(series[end-dt.timedelta(days=i)] for i in range(7))
def changes(series):
    vals=[]; e=last
    while True:
        try: vals.append(wk(series,e))
        except KeyError: break
        e-=dt.timedelta(days=7)
    ch=[F(vals[i],vals[i+1])-1 for i in range(len(vals)-1)]
    return vals,ch
def rank(ch):
    cur=ch[0]; earlier=ch[1:]
    s=sorted(ch); n=len(s)
    m=s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2
    beyond=all(abs(cur-m)>abs(h-m) for h in earlier)
    return float(cur),len(earlier),float(m),beyond,float(min(earlier)),float(max(earlier)), float(F(1,len(earlier)+1))
for name,s in (('total',tot),('iOS',ios),('Android',and_)):
    v,ch=changes(s)
    print(name, v[:3], len(v), rank(ch))
# W0
v,ch=changes(tot)
print('W0', rank(ch[1:]))
print('all changes %', [round(float(c)*100,2) for c in ch])
