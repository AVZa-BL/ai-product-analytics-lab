import re
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
L=open(P,encoding='utf8').read().split('\n')
bounds={'T26':(52393,53762),'T27':(53762,60889),'T28':(60889,67373),'T29':(67373,73133),'T30':(73133,79416),'T31':(79416,80016),'T32':(80016,87693),'T33':(87693,89596),'T34':(89596,98765),'T35':(98765,103930),'T36':(103930,114594)}
for t,(a,b) in bounds.items():
    tot=0;n=0; rows=0
    for i in range(a,b):
        l=L[i]
        if l.startswith('| `test_') :
            n+=1
            m=re.search(r'\((\d+) rows?\)',l)
            if m: rows+=int(m.group(1))
            else: print(t,'no rowcount',l[:80])
        elif l.startswith('| `') and 'rows)' in l[:200] and not l.startswith('| `test_'):
            m=re.search(r'\((\d+) (rows|forms)\)',l[:200])
            print(t,'other',l[:60])
    # claims
    cl=[]
    for i in range(a,b):
        for m in re.finditer(r'`(tests/[\w/\.]+)` (?:holds|adds|gains) (\d+) tests? of (\d+) rows?',L[i]):
            cl.append((m.group(1),int(m.group(2)),int(m.group(3))))
    print(t,'table tests',n,'rows',rows,'claims',cl)
