import json, sys
W='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state/'
st={m['path'].removeprefix('src/analyst_iv_diagnose/'):m for m in json.load(open(W+'stubs.json'))}
bt={m['path'].removeprefix('src/analyst_iv_diagnose/'):m for m in json.load(open(W+'built-src.json'))}
out={}
def norm(s): return ' '.join(str(s).split())
for mod in sorted(st):
    s=st[mod]
    if mod not in bt:
        out[mod]={'status':'not built','public':[p['name'] for p in s['public']]}
        continue
    b=bt[mod]
    sp={p['name']:p for p in s['public']}; bp={p['name']:p for p in b['public']}
    diffs=[]
    for n,p in sp.items():
        q=bp.get(n)
        if q is None:
            diffs.append((n,'missing in built',p['kind'],p['line']));continue
        if p['kind']!=q['kind']:
            diffs.append((n,'kind',f"stub {p['kind']} / built {q['kind']}",q['line']));continue
        if p['kind']=='function':
            if norm(p['sig'])!=norm(q['sig']): diffs.append((n,'signature',f"stub {p['sig']}  |  built {q['sig']}",q['line']))
        elif p['kind']=='constant':
            if norm(p['value'])!=norm(q['value']) or norm(p['annotation'])!=norm(q['annotation']):
                diffs.append((n,'constant',f"stub {p['annotation']} = {p['value'][:100]}  |  built {q['annotation']} = {q['value'][:100]}",q['line']))
        elif p['kind']=='class':
            if p['bases']!=q['bases'] or p['decorators']!=q['decorators']:
                diffs.append((n,'class header',f"stub {p['bases']} {p['decorators']} | built {q['bases']} {q['decorators']}",q['line']))
            sf=[norm(f) for f in p['fields']]; bf=[norm(f) for f in q['fields']]
            if sf!=bf:
                diffs.append((n,'fields',f"stub-only {[f for f in sf if f not in bf]} | built-only {[f for f in bf if f not in sf]}",q['line']))
            sm={m['name']:m for m in p['methods']}; bm={m['name']:m for m in q['methods']}
            for k in sm:
                if k not in bm: diffs.append((n+'.'+k,'method missing in built','',q['line']))
                elif norm(sm[k]['sig'])!=norm(bm[k]['sig']): diffs.append((n+'.'+k,'method signature',f"stub {sm[k]['sig']} | built {bm[k]['sig']}",bm[k]['line']))
            for k in bm:
                if k not in sm: diffs.append((n+'.'+k,'method only in built','',bm[k]['line']))
            if sorted(p['members'])!=sorted(q['members']):
                diffs.append((n,'members',f"stub {p['members']} | built {q['members']}",q['line']))
    for n,q in bp.items():
        if n not in sp: diffs.append((n,'only in built',q['kind'],q['line']))
    out[mod]={'status':'built','lines':b['lines'],'diffs':diffs,'stub_public':len(sp),'built_public':len(bp)}
json.dump(out,open(W+'stub_vs_built.json','w'),indent=1)
for mod,o in out.items():
    if o['status']=='not built': print(f"{mod}: NOT BUILT ({len(o['public'])} public names in stub)"); continue
    print(f"{mod}: built {o['lines']} lines, stub {o['stub_public']} public / built {o['built_public']}; {len(o['diffs'])} differences")
