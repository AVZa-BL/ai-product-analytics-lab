"""Mutation attacks: take each Pass row of the retention rule files and change one thing."""
import json, re, glob
from lib import *
rows=[]
for fn in ['retention_words','retention_figures','frames','binding','contrast','events']:
    d=json.load(open(f'copy/tests/data/rules/{fn}.json'))
    rows += [dict(r, _file=fn) for r in (d if isinstance(d,list) else d.get('rows',d))]
base_rows=[r for r in rows if r.get('ok') and r.get('age') not in (None,'none')]
print('pass rows with age', len(base_rows))
NUM=re.compile(r'(?<![\w.])-?\+?[0-9][0-9,]*(?:\.[0-9]+)?')
def with_text(r,t,cites=None):
    r2=dict(r); r2['text']=t
    if cites is not None: r2['cites']=cites
    return r2
def go(cls,label,r2):
    perr,res=run(r2)
    acc = perr is None and not res
    LOG.append(dict(cls=cls,label=label,text=r2['text'],accepted=acc,legit=False,detail=perr or '; '.join(f'{k}:{v[0][:70]}' for k,v in res.items()),cites=r2['cites']))
    return acc
ok_rows=[]
for r in base_rows:
    perr,res=run(r)
    if perr is None and not res: ok_rows.append(r)
print('pass rows that pass in my harness', len(ok_rows))
def bump(tok):
    m=re.search(r'[0-9]',tok[::-1]); 
    i=len(tok)-1-m.start()
    d=int(tok[i]); nd=(d+1)%10 if d!=9 else 8
    return tok[:i]+str(nd)+tok[i+1:]
accepted=[]
for r in ok_rows:
    t=r['text']; ident=r['id']+'|'+r['_file']
    toks=list(NUM.finditer(t))
    # 1 digit perturb of each number
    for m in toks:
        t2=t[:m.start()]+bump(m.group())+t[m.end():]
        if go('M1 retention row: one figure changed',f'{ident} {m.group()}',with_text(r,t2)): accepted.append(('M1',ident,m.group(),t2))
    # 2 swap each pair of distinct numbers
    for i in range(len(toks)):
        for j in range(i+1,len(toks)):
            a,b=toks[i],toks[j]
            if a.group()==b.group(): continue
            t2=t[:a.start()]+b.group()+t[a.end():b.start()]+a.group()+t[b.end():]
            if go('M2 retention row: two figures swapped',f'{ident} {a.group()}<->{b.group()}',with_text(r,t2)): accepted.append(('M2',ident,a.group()+'<->'+b.group(),t2))
    # 3 word flips
    for a_,b_ in [('fell','rose'),('rose','fell'),('against','from'),('below','above'),('larger','smaller'),('iOS','Android'),('Android','iOS'),('distinguishable','not distinguishable'),('not distinguishable','distinguishable'),(' before',' after'),('first','last'),('precedes','follows'),('platform','country')]:
        if a_ in t:
            t2=t.replace(a_,b_,1)
            if go('M3 retention row: a word flipped',f'{ident} {a_}->{b_}',with_text(r,t2)): accepted.append(('M3',ident,a_+'->'+b_,t2))
    # 4 drop each cite
    cs=r['cites']
    for k in range(len(cs)):
        c2=cs[:k]+cs[k+1:]
        if not c2: continue
        if go('M4 retention row: one cite dropped',f'{ident} -{cs[k][:60]}',with_text(r,t,c2)): accepted.append(('M4',ident,cs[k][:70],t))
    # 5 typed field changes
    for fld,val in [('age','none'),('segment','all' if r['segment']!='all' else 'none'),('windows','none'),('metric','none'),('kind','accounts'),('section','premise')]:
        if r.get(fld)==val: continue
        r2=dict(r); r2[fld]=val
        if go('M5 retention row: a typed field changed',f'{ident} {fld}={val}',r2): accepted.append(('M5',ident,f'{fld}={val}',t))
json.dump(accepted,open('mut_accepted.json','w'),indent=1)
print('accepted mutations', len(accepted))
