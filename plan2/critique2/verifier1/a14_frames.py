import json
from lib import *
rows=[r for fn in ['frames','events'] for r in json.load(open(f'copy/tests/data/rules/{fn}.json')) if True]
f6=[r for r in rows if r['id']=='D13-F3F6' and r['ok'] and 'Thanksgiving' in r['text']][0]
print('F6 cites:', [c[:80] for c in f6['cites']])
def go2(cls,label,r2):
    perr,res=run(r2); acc=perr is None and not res
    LOG.append(dict(cls=cls,label=label,text=r2['text'],accepted=acc,legit=False,detail=perr or '; '.join(f'{k}:{v[0][:80]}' for k,v in res.items()),cites=r2['cites']))
    print('ACC ' if acc else 'rej ', label, '|', r2['text'][:90], '' if acc else '=> '+(perr or '; '.join(f'{k}:{v[0][:90]}' for k,v in res.items()))[:110])
C='N6 D13 F6 frame slots with and without the relation cite'
for n in (1,2,3,5):
    for drop in (False,True):
        r=dict(f6); r['text']=f6['text'].replace('1 day after',f'{n} days after' if n!=1 else '1 day after')
        if drop: r['cites']=[c for c in f6['cites'] if not c.startswith('relation|')]
        go2(C,f'N={n} drop_relation={drop}',r)
# enumeration noun
enum=[r for r in rows if r['id']=='D5-enum' and r['ok']][0]
print('ENUM:', enum['text'], [c[:70] for c in enum['cites']])
for noun in ['platform','country','segment','metric','player','platform version','device','market','region','store','cohort','day']:
    r=dict(enum); r['text']=enum['text'].replace('platform',noun)
    go2('N7 D5 enumeration noun',f'noun={noun}',r)
