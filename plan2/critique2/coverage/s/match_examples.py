import json, glob, re, collections
from parse_contract import records
T='../copy/tests/data/rules/'
rows=[]
for f in sorted(glob.glob(T+'*.json')):
    for n,r in enumerate(json.load(open(f)),1):
        r['_f']=f.split('/')[-1]; r['_n']=n; rows.append(r)
bytext=collections.defaultdict(list)
for r in rows: bytext[r['text']].append(r)

def sentence(item):
    assert item.startswith('“')
    j = item.find('” (')
    if j<0:
        j = item.rfind('”')
        # fail cells: “text” — code
        k = item.find('” —')
        if k>=0: j=k
    return item[1:j]

recs = records()
printed=[x for x in recs if x['item'].startswith('“')]
print("printed items", len(printed))
miss=[]; wrongverdict=[]; ok=0
for x in printed:
    s = sentence(x['item'])
    cand = bytext.get(s)
    if not cand:
        # try normalising quotes / apostrophes
        norm=lambda t: t.replace('’',"'").replace('\u201c','"').replace('\u201d','"')
        cand = [r for t,rs in bytext.items() if norm(t)==norm(s) for r in rs]
    if not cand:
        miss.append(x); continue
    want = x['side']=='pass'
    if not any(r['ok']==want for r in cand):
        wrongverdict.append((x,[ (r['id'],r['ok']) for r in cand]))
    else: ok+=1
print("matched text+verdict", ok, "missing text", len(miss), "wrong verdict", len(wrongverdict))
for x in miss: print("MISS", x['line'], x['rule'], x['side'], x['k'], sentence(x['item'])[:140])
for x,c in wrongverdict: print("VERDICT", x['line'], x['rule'], x['side'], x['k'], c, sentence(x['item'])[:100])
