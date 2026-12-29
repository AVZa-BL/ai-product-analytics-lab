import json, glob, re, collections
from parse_contract import records
T='../copy/tests/data/rules/'
rows=[]
for f in sorted(glob.glob(T+'*.json')):
    for n,r in enumerate(json.load(open(f)),1):
        r['_f']=f.split('/')[-1]; r['_n']=n; rows.append(r)
fails=[r for r in rows if not r['ok']]
whys=collections.Counter(r['why'] for r in fails)
recs=records()
def tail(item):
    m = re.search(r' — ([^—]+)$', item)
    return m.group(1).strip() if m else None
res=collections.defaultdict(list)
for x in recs:
    if x['side']!='fail': continue
    t=tail(x['item'])
    if t is None:
        print("NO TAIL", x['line'], x['rule'], x['item'][:100]); continue
    base=re.sub(r'\s*\(.*?\)\s*$','',t).strip()   # drop trailing parenthetical
    m=[w for w in whys if w==base or w.startswith(base) or base.startswith(w)]
    x['tail']=base; x['whys']=m
    res[base].append(x)
unmatched=[(b,xs) for b,xs in res.items() if not xs[0]['whys']]
print("distinct tails", len(res), "unmatched", len(unmatched))
for b,xs in unmatched:
    print(repr(b), [ (x['line'],x['rule'],x['k']) for x in xs])
# count: tails needing multiple rows
for b,xs in res.items():
    n=sum(whys[w] for w in xs[0]['whys'])
    if len(xs)>n: print("FEWER ROWS THAN CELLS", repr(b), "cells",len(xs),"rows with why",n, xs[0]['whys'])
