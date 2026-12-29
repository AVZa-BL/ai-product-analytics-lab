import ast, os, json, sys
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
FINAL=f"{P}/sandbox2/analyst-iv-diagnose"
def safe(node):
    for n in ast.walk(node):
        if isinstance(n,(ast.Call,ast.Attribute,ast.Lambda,ast.ListComp,ast.GeneratorExp,ast.SetComp,ast.DictComp)): return False
    return True
def load(path):
    tree=ast.parse(open(path).read())
    ns={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and safe(node.value):
            try: exec(compile(ast.Module([node],[]),path,"exec"),ns)
            except Exception: pass
        elif isinstance(node,ast.AugAssign) and safe(node.value):
            try: exec(compile(ast.Module([node],[]),path,"exec"),ns)
            except Exception: pass
    for k in ("MUTATIONS","M"):
        if k in ns and isinstance(ns[k],(list,tuple)) and ns[k]: return ns[k]
    return None
def norm(m):
    if isinstance(m,dict): return None
    if len(m)==2 and isinstance(m[1],(list,tuple)) and m[1] and isinstance(m[1][0],(list,tuple)): return m[0], list(m[1])
    if len(m)>=4 and all(isinstance(x,str) for x in m[:4]):
        # either (desc,file,old,new) or (file,old,new,desc)
        if m[0].endswith(".py") or "/" in m[0] and m[0].endswith(".py"): return m[3],[(m[0],m[1],m[2])]
        return m[0],[(m[1],m[2],m[3])]
    return None
def find(path):
    for c in (path,"src/analyst_iv_diagnose/"+path,"tests/"+path):
        if os.path.exists(f"{FINAL}/{c}"): return c
res={}
for t in sys.argv[1:]:
    for f in ("mutate.py","mutations_list.py"):
        fp=f"{P}/work/{t}/{f}"
        if not os.path.exists(fp): continue
        ml=load(fp)
        if not ml: print(t,f,"no list"); continue
        tot=ok=0; bad=[]
        for m in ml:
            n=norm(m)
            if not n: continue
            desc,edits=n; tot+=1; good=True
            for path,old,new in edits:
                rp=find(path)
                if rp is None: good=False; bad.append((desc,"nofile "+path)); break
                c=open(f"{FINAL}/{rp}").read().count(old)
                if c!=1: good=False; bad.append((desc,f"count {c} in {rp}")); break
            ok+=good
        print(t,f,"total",tot,"still applies exactly once",ok)
        res[f"{t}/{f}"]=bad
json.dump(res,open("drift.json","w"),indent=1)
