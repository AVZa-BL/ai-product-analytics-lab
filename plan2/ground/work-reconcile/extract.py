"""Independent extraction of the Pass/Fail items of contract section 8 (own code, not A's or B's)."""
import re, json
C='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md'
lines=open(C,encoding='utf-8').read().split('\n')
def split_row(s):
    cells=[];cur='';tick=False;i=0
    s=s.strip()
    assert s.startswith('|') and s.endswith('|')
    s=s[1:-1]
    while i<len(s):
        ch=s[i]
        if ch=='`': tick=not tick
        if ch=='\\' and i+1<len(s) and s[i+1]=='|' :
            cur+='\\|'; i+=2; continue
        if ch=='|' and not tick:
            cells.append(cur.strip()); cur=''
        else: cur+=ch
        i+=1
    cells.append(cur.strip())
    return cells
def rows():
    out=[]
    sect=None
    for n,l in enumerate(lines,1):
        m=re.match(r'### (8\.\d)',l)
        if m: sect=m.group(1)
        if sect in ('8.1','8.2','8.3','8.4','8.5','8.6') and l.startswith('|') and not l.startswith('| ---'):
            c=split_row(l)
            if c[0] in ('Id','Class','Kind') : continue
            if sect=='8.3' and len(c)==5 and c[0] in ('`describes`','`accounts`','`coincides`','`hypothesis`','`acts`'): continue
            out.append((n,sect,c))
    return out
if __name__=='__main__':
    R=rows()
    print(len(R))
    ncol={}
    for n,s,c in R: ncol.setdefault(len(c),0); ncol[len(c)]+=1
    print(ncol)
    items=[]
    for n,s,c in R:
        for col,name in ((c[-2],'P'),(c[-1],'F')):
            for k,it in enumerate(col.split('<br>'),1):
                items.append(dict(line=n,sect=s,row=c[0],ok=(name=='P'),k=k,raw=it.strip()))
    print(len(items), sum(1 for i in items if i['ok']), sum(1 for i in items if not i['ok']))
    json.dump(items,open('items.json','w'),ensure_ascii=False,indent=1)
