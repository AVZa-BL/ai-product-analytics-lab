import re, os, sys, difflib, collections
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=base+'sandbox2/'
def blocks(t):
    txt=open(f'{base}sections/T{t:02d}.md').read()
    out=[]
    for m in re.finditer(r'<!-- file: ([^\n]+?) -->\n(`{3,4})(\w*)\n(.*?)\n\2',txt,re.S):
        out.append((m.group(1),m.group(4)))
    return out,txt
allb={}
for t in range(0,26):
    b,_=blocks(t)
    allb[t]=b
# last quote wins: for each file the last section in which it is quoted (<=25)
last={}
for t in range(0,26):
    for f,c in allb[t]:
        last[f]=(t,c)
for t in range(18,26):
    b,txt=blocks(t)
    print(f'=== T{t}: {len(b)} file blocks')
    for f,c in b:
        p=proj+f
        isl = last[f][0]==t
        if not os.path.exists(p):
            print('  MISSING in sandbox:',f); continue
        cur=open(p).read().rstrip('\n')
        same = (cur==c.rstrip('\n'))
        later=[u for u in range(t+1,26) if any(ff==f for ff,_ in allb[u])]
        tag='same' if same else 'DIFF'
        print(f'  {tag:5} {f.replace("analyst-iv-diagnose/","")}  last_quote={last[f][0]} later_quotes={later}')
        if not same and isl:
            d=list(difflib.unified_diff(c.rstrip('\n').split('\n'),cur.split('\n'),lineterm='',n=0))
            print('     (last quote differs from sandbox):', len(d),'diff lines'); print('\n'.join(d[:14]))
