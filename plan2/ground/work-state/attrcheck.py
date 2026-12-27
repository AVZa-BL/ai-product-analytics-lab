import ast,sys,json
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state')
U=json.load(open(W/'universe.json'))
def members(o,classes):
    s=set()
    for k,v in U[o].items():
        if '.' in k and k.split('.')[0] in classes: s.add(k.split('.')[1])
    return s
CL={'Sentence','DraftReport','Dropped','Entry','Fact','Ledger','Problem','Question','Gates','Blocker','Attempt','AttemptLog','RangeView','EventGate','Condition','Figure','Stamp'}
for fn in sys.argv[1:]:
    tree=ast.parse(Path(fn).read_text())
    used={}
    for n in ast.walk(tree):
        if isinstance(n,ast.Attribute): used.setdefault(n.attr,[]).append(n.lineno)
    for cls in sorted({c for c in CL}):
        hm=members('heavy',{cls}); bm=members('built',{cls}); 
        if not hm: continue
        gone=[a for a in sorted(hm-bm) if a in used]
        if gone: print(f"{Path(fn).name}: heavy {cls} members used here and absent from built {cls}: {gone}  lines {[used[a][:3] for a in gone]}")
