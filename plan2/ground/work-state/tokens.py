import json,re,sys
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state')
U=json.load(open(W/'universe.json'))
# module list built / stub
built_mods={v[0][1] for v in []}
def where(name):
    res={}
    for o in ('built','built-tests','stub','heavy','main'):
        d=U[o]
        # exact, or Class.member bare member name
        if name in d: res[o]=d[name]
    return res
tok=re.compile(r'[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*')
STOP=set('the and for with from that this when each have has not are was can its any all but one two new old own use used uses see per via end set get run row rows ids id'.split())
def interesting(t):
    base=t.split('.')[-1]
    return ('_' in t) or any(c.isupper() for c in t[1:]) or t.isupper() or '.' in t
res={}
for f in sorted(W.glob('notes/T*.txt')):
    tid=f.stem
    text=f.read_text()
    seen={}
    for m in tok.finditer(text):
        t=m.group(0)
        if len(t)<3 or t.lower() in STOP: continue
        if not interesting(t): continue
        seen[t]=seen.get(t,0)+1
    res[tid]=seen
json.dump(res,open(W/'tokens.json','w'),indent=1)
print({k:len(v) for k,v in res.items()})
