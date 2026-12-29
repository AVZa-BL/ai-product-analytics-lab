import csv, datetime as dt
D=dt.date; td=dt.timedelta
ev=[]
for r in csv.DictReader(open('data/changelog.csv')):
    s=D.fromisoformat(r['start']); e=D.fromisoformat(r['end']) if r['end'] else s
    ev.append((s,e,r['text']))
L=14
days=[D(2026,11,16)+td(days=i) for i in range(14)]
def cnt(d): return sum(1 for s,e,_ in ev if s<=d and e>=d-td(days=L))
print([ (d.isoformat()[5:],cnt(d)) for d in days])
for onset in (D(2026,11,23),D(2026,11,25)):
    n=cnt(onset); print(onset, 'n_in_L', n, 'days>=', sum(cnt(d)>=n for d in days))
from collections import Counter
print(Counter(cnt(d) for d in days))
# alternative: if pause were logged (ev7 at 2026-11-23) -> 3 events
ev.append((D(2026,11,23),D(2026,11,23),'pause'))
for onset in (D(2026,11,23),):
    n=cnt(onset); print('with pause',onset,n,sum(cnt(d)>=n for d in days))
