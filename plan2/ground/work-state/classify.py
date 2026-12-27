import json,re,sys
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state')
U=json.load(open(W/'universe.json')); T=json.load(open(W/'tokens.json'))
built_modules={o[1] for d in (U['built'],) for v in d.values() for o in v}
stub_modules={o[1] for d in (U['stub'],) for v in d.values() for o in v}
def look(name,o): return U[o].get(name)
rows={}
for tid,toks in T.items():
    cls={'built':[],'stub-only':[],'heavy-only':[],'main':[],'tests':[],'none':[]}
    for t in sorted(toks):
        parts=t.split('.')
        # dotted: module.name
        name=t
        key=None
        cands=[t]
        if len(parts)>1:
            cands=['.'.join(parts[-2:]),parts[-1]] if parts[-2][:1].isupper() else [parts[-1]]
            if parts[0] in ('analyst_iv','analyst_iv_diagnose','tests'): pass
        hit=None
        for c in cands:
            for o,label in (('built','built'),('built-tests','tests'),('stub','stub-only'),('main','main'),('heavy','heavy-only')):
                h=look(c,o)
                if h:
                    hit=(label,c,h);break
            if hit:break
        if not hit: cls['none'].append(t); continue
        label,c,h=hit
        cls[label].append((t,c,[f"{x[1]}:{x[3]}({x[2]})" for x in h][:3]))
    rows[tid]=cls
json.dump(rows,open(W/'classified.json','w'),indent=1)
for tid in sys.argv[1:]:
    c=rows[tid]
    print('=====',tid)
    for k in ('built','tests','stub-only','main','heavy-only'):
        print(' ',k,':',', '.join(f"{t}[{h[0] if h else ''}]" for t,_,h in c[k]))
    print('  none:',', '.join(c['none']))
