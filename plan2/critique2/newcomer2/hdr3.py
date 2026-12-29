import re,ast
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
last={}
for i,l in enumerate(lines[:52393]):
    m=re.match(r"^<!-- file: (\S+\.py) -->",l)
    if m:
        fence=re.match(r"^(`{3,})",lines[i+1]).group(1)
        k=i+2; txt=[]
        while lines[k].strip()!=fence: txt.append(lines[k]); k+=1
        last[m.group(1)]=(i,"\n".join(txt))
for path,(i,txt) in last.items():
    if "# Origin:" not in txt.split('"""')[0]: continue
    L=txt.split("\n"); hdr=[]
    for l in L:
        if l.startswith("#"): hdr.append(l)
        else: break
    groups={}
    cur=None
    for l in hdr:
        m=re.match(r"# (Kept as written there|Adapted here|Left out here|New here):(.*)",l)
        if m: cur=m.group(1); s=m.group(2)
        elif cur and l.startswith("# ") and not l.startswith("# Origin"): s=l[2:]
        else: continue
        groups.setdefault(cur,"")
        groups[cur]+=" "+re.sub(r"\(was [^)]*\)","",s)
    names={g:set(re.findall(r"[A-Za-z_][A-Za-z_0-9]*",s)) for g,s in groups.items()}
    allnames=set().union(*names.values()) if names else set()
    try: tree=ast.parse(txt)
    except Exception as e: print(path,"parse",e); continue
    defs=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]+[t.id for n in tree.body if isinstance(n,ast.Assign) for t in n.targets if isinstance(t,ast.Name)]+[n.target.id for n in tree.body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name)]
    missing=[d for d in defs if d not in allnames]
    print(path.split('/')[-1], "groups",sorted(groups), "defs",len(defs),"unnamed",len(missing), "New names listed:",len(names.get('New here',())))
