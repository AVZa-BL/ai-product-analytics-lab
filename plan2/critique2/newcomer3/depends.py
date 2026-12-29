import re
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
L=open(P,encoding='utf8').read().split('\n')
idx={}
for l in L[363:410]:
    if l.startswith('| [T'):
        c=[x.strip() for x in l.split('|')]
        idx[re.match(r'\[(T\d+)\]',c[1]).group(1)]=c
cur=None
for i,l in enumerate(L):
    m=re.match(r'## Task (T\d+) ',l)
    if m: cur=m.group(1)
    if cur and l.startswith('**Depends on.**') and i>52000:
        secd=sorted(set(re.findall(r'\bT\d\d\b',l)))
        idd=sorted(set(re.findall(r'\bT\d\d\b',idx[cur][5])))
        if idd!=secd: print(cur,'index',idd,'section',secd,'line',i+1)
        cur=None
