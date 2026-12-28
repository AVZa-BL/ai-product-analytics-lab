import json, sys, dis, types, pathlib, ast
cov=json.load(open(sys.argv[1]))
root='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose/'
mods=sys.argv[2:]
def lines_of(code, acc):
    for _,l in dis.findlinestarts(code):
        if l: acc.add(l)
    for c in code.co_consts:
        if isinstance(c, types.CodeType): lines_of(c, acc)
for m in mods:
    p=root+m
    src=open(p).read()
    code=compile(src,p,'exec')
    ex=set(); lines_of(code,ex)
    ran=set(cov.get(p,[]))
    miss=sorted(ex-ran)
    lines=src.split('\n')
    print(f'== {m}: {len(ex)} executable lines, {len(miss)} never run')
    # group consecutive
    grp=[]
    for l in miss:
        if grp and l-grp[-1][1]<=1: grp[-1][1]=l
        else: grp.append([l,l])
    for a,b in grp:
        print(f'  {a}-{b}: {lines[a-1].strip()[:110]}')
