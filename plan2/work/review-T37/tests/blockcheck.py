import re,sys,os
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
SB=P+'sandbox2/'
bad=0
for t in sys.argv[1:]:
    txt=open(P+f'sections/{t}.md').read()
    for m in re.finditer(r'<!-- file: ([^>]+?) -->\n(`{3,})[^\n]*\n(.*?)\n\2\n',txt,re.S):
        path,fence,body=m.group(1),m.group(2),m.group(3)
        real=SB+path
        if not os.path.exists(real): print(t,path,'MISSING in sandbox'); bad+=1; continue
        cur=open(real).read()
        if cur.rstrip('\n')!=body.rstrip('\n'):
            bad+=1
            import difflib
            d=list(difflib.unified_diff(body.splitlines(),cur.splitlines(),lineterm='',n=0))
            print(t,path,'DIFFERS',len(d)); print('\n'.join(d[:8]))
        else: print(t,path,'same')
print('bad',bad)
