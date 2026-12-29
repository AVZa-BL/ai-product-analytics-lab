import re,ast
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
def block(start):
    fence=re.match(r"^(`{3,})",lines[start+1]).group(1)
    k=start+2; txt=[]
    while lines[k].strip()!=fence: txt.append(lines[k]); k+=1
    return "\n".join(txt)
for ln in (48192-3, 48878-3):
    # find the file marker before
    j=ln
    while not lines[j].startswith("<!-- file:"): j-=1
    txt=block(j); path=lines[j]
    hdr=[l for l in txt.split("\n") if l.startswith("#")][:12]
    names=set()
    cur=None
    for l in hdr:
        m=re.match(r"# (Kept as written there|Adapted here|New here):(.*)",l)
        if m: cur=m.group(1); s=m.group(2)
        elif cur and l.startswith("# ") and not l.startswith("# Origin"): s=l[2:]
        else: continue
        for n in re.findall(r"[A-Za-z_][A-Za-z_0-9]*",re.sub(r"\(was [^)]*\)","",s)): names.add(n)
    tree=ast.parse(txt)
    defs=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]+[t.id for n in tree.body if isinstance(n,ast.Assign) for t in n.targets if isinstance(t,ast.Name)]+[n.target.id for n in tree.body if isinstance(n,ast.AnnAssign)]
    missing=[d for d in defs if d not in names and d not in("Final",)]
    print(path); print(" defs",len(defs),"in header",len([d for d in defs if d in names]),"not in header",len(missing)); print(" ",missing[:40])
