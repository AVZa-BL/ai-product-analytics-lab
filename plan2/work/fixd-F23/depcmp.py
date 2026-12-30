import re, json, sys
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
fj=json.load(open(P+'/final.json'))
deps={t['id']:t['depends_on'] for t in fj['tasks']}
def expand(txt):
    out=set()
    for m in re.finditer(r'T(\d\d) to T(\d\d)',txt):
        out|={f'T{n:02d}' for n in range(int(m.group(1)),int(m.group(2))+1)}
    out|=set(re.findall(r'\bT\d\d\b',txt))
    return out
for tid in deps:
    p=f'{P}/sections/{tid}.md'
    lines=open(p,encoding='utf8').read().split('\n')
    dl=[l for l in lines[:80] if l.startswith('**Depends on')]
    if not dl: print(tid,'NO LINE'); continue
    named=expand(dl[0])-{tid}
    idx=set(deps[tid])
    if named!=idx:
        print(tid,'index',sorted(idx),'prose',sorted(named),'prose-only',sorted(named-idx),'index-only',sorted(idx-named))
