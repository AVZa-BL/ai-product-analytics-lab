import re,ast
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md"
lines=open(P,encoding='utf-8').read().split("\n")
heads=[(i,re.match(r"^## (?:Manual task|Task) (T\d\d)",l).group(1)) for i,l in enumerate(lines) if re.match(r"^## (?:Manual task|Task) T\d\d",l)]
ends=[i for i,l in enumerate(lines) if l.startswith("## ")]
first={}  # path -> first task
blocks=[]
for hi,(i,t) in enumerate(heads):
    nxt=min(e for e in ends if e>i)
    j=i
    while j<nxt:
        m=re.match(r"^<!-- (file|patch): (\S+) -->",lines[j])
        if m and m.group(1)=="file":
            path=m.group(2)
            fence=re.match(r"^(`{3,})",lines[j+1]).group(1)
            k=j+2; txt=[]
            while lines[k].strip()!=fence: txt.append(lines[k]); k+=1
            first.setdefault(path,t)
            blocks.append((t,path,"\n".join(txt),j))
            j=k
        j+=1
def mod_path(mod):
    if mod.startswith("analyst_iv_diagnose"):
        p="analyst-iv-diagnose/src/"+mod.replace(".","/")
        for cand in (p+".py",p+"/__init__.py"):
            if cand in first: return cand
    elif mod.startswith("tests"):
        p="analyst-iv-diagnose/"+mod.replace(".","/")
        for cand in (p+".py",p+"/__init__.py"):
            if cand in first: return cand
    return None
bad=[]
for t,path,txt,line in blocks:
    if not path.endswith(".py"): continue
    if not ("T13"<=t<="T25"): continue
    try: tree=ast.parse(txt)
    except Exception as e: print("parse fail",path,e); continue
    for node in ast.walk(tree):
        mods=[]
        if isinstance(node,ast.ImportFrom) and node.module: 
            mods=[node.module]+[node.module+"."+a.name for a in node.names]
        elif isinstance(node,ast.Import): mods=[a.name for a in node.names]
        for m in mods:
            if m.startswith("analyst_iv_diagnose") or m.startswith("tests"):
                p=mod_path(m)
                if p and first[p]>t:
                    bad.append((t,path,m,first[p]))
print(sorted(set(bad)))

print("---- names check")
def defined(tree):
    names=set()
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): names.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                for x in ast.walk(tg):
                    if isinstance(x,ast.Name): names.add(x.id)
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names.add(n.target.id)
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: names.add((a.asname or a.name).split(".")[0])
        elif isinstance(n,(ast.If,ast.Try)):
            for x in ast.walk(n):
                if isinstance(x,(ast.FunctionDef,ast.ClassDef)): names.add(x.name)
                if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store): names.add(x.id)
    return names
# latest version of each path as of task t (blocks in doc order; tasks in order)
order=sorted(range(len(blocks)),key=lambda i:(blocks[i][0],blocks[i][3]))
cur={}
issues=[]
last_task=None
snap={}
for i in order:
    t,path,txt,line=blocks[i]
    # before processing this block, snapshot at start of task? simply process sequentially
    if path.endswith(".py"):
        try: cur[path]=(defined(ast.parse(txt)),t)
        except Exception: pass
    snap[(t,path)]=None
# second pass: for each block in T13-T25 check imports against final-of-task state
final_by_task={}
cur={}
for i in order:
    t,path,txt,line=blocks[i]
    if path.endswith(".py"):
        try: cur[path]=defined(ast.parse(txt))
        except Exception: pass
    final_by_task[t]=dict(cur)
for t,path,txt,line in blocks:
    if not path.endswith(".py") or not ("T13"<=t<="T25"): continue
    tree=ast.parse(txt)
    state=final_by_task[t]
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom) and node.module and (node.module.startswith("analyst_iv_diagnose") or node.module.startswith("tests")):
            p=mod_path(node.module)
            if not p: continue
            if p not in state: continue
            for a in node.names:
                if a.name!="*" and a.name not in state[p] and mod_path(node.module+"."+a.name) is None:
                    issues.append((t,path,node.module,a.name))
print(sorted(set(issues)))
