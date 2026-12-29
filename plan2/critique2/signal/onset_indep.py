import csv, datetime as dt
D=dt.date; td=dt.timedelta
rows=list(csv.DictReader(open('data/breakdown.csv')))
def series(pred):
    s={}
    for r in rows:
        if pred(r):
            d=D.fromisoformat(r['period']); s[d]=s.get(d,0)+int(r['value'])
    return s
tot=series(lambda r:r['platform']=='(total)')
ios=series(lambda r:r['platform']=='iOS')
andr=series(lambda r:r['platform']=='Android')
cur_last=D(2026,11,29); base_first=D(2026,11,16)
def onset(s, fall=True, k=4, first=base_first, last=cur_last):
    days=[first+td(days=i) for i in range((last-first).days+1)]
    for d in days:
        ok=True
        e=d
        while e<=last:
            # same weekday as e over the k weeks before d: days in [d-7k, d-1] with weekday == e.weekday()
            base=[x for x in (d-td(days=j) for j in range(1,7*k+1)) if x.weekday()==e.weekday()]
            assert len(base)==k
            vals=[s[x] for x in base]
            if fall: good = s[e] < min(vals)
            else: good = s[e] > max(vals)
            if not good: ok=False;break
            e+=td(days=1)
        if ok:
            return d, (last-d).days+1, d==first
    return None
for n,s,f in (('total',tot,True),('iOS',ios,True),('Android',andr,False),('Android-fall',andr,True)):
    print(n, onset(s,f))
