import re, json, sys
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
counts=json.load(open(P+'work/review-T37/tests/counts.json'))
allc={}
for f,c in counts.items():
    for t,n in c.items(): allc.setdefault(t,[]).append((f,n))
for t in sys.argv[1:]:
    txt=open(P+f'sections/{t}.md').read()
    for m in re.finditer(r'^\| `(test_\w+)`(?: \(([^)]*)\))? \|',txt,re.M):
        name,rows=m.group(1),m.group(2)
        act=allc.get(name)
        stated=None
        if rows:
            mm=re.search(r'(\d+) rows?',rows)
            stated=int(mm.group(1)) if mm else rows
        flag=''
        if act is None: flag='NOT COLLECTED'
        elif stated is not None and isinstance(stated,int) and sum(n for _,n in act)!=stated: flag='MISMATCH'
        if flag or True: print(t,name,'stated',stated,'actual',act,flag)
