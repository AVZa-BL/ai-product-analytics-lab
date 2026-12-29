import ast,sys,pathlib,collections,re
root=pathlib.Path(sys.argv[1]); src=root/'src/analyst_iv_diagnose'; tests=root/'tests'
defs=[]  # (module,name,lineno,kind)
loads=collections.Counter()
strs=collections.Counter()
for p in src.rglob('*.py'):
    t=ast.parse(p.read_text())
    mod=str(p.relative_to(src))
    for n in ast.walk(t):
        if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load): loads[n.id]+=1
        elif isinstance(n,ast.Attribute): loads[n.attr]+=1
        elif isinstance(n,ast.alias): loads[n.name]+=1
        elif isinstance(n,ast.Constant) and isinstance(n.value,str):
            for w in re.findall(r'[A-Za-z_][A-Za-z_0-9]*',n.value): strs[w]+=1
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): defs.append((mod,n.name,n.lineno))
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): defs.append((mod,tg.id,n.lineno))
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): defs.append((mod,n.target.id,n.lineno))
        if isinstance(n,ast.ClassDef):
            for m in n.body:
                if isinstance(m,ast.FunctionDef) and not m.name.startswith('__'): defs.append((mod,n.name+'.'+m.name,m.lineno))
ttext=' '.join(p.read_text() for p in tests.rglob('*.py'))
tw=collections.Counter(re.findall(r'[A-Za-z_][A-Za-z_0-9]*',ttext))
for mod,name,ln in defs:
    short=name.split('.')[-1]
    if short.startswith('__') : continue
    if loads[short]==0:
        print(f"{mod}:{ln} {name} src-loads=0 in-strings={strs[short]} tests={tw[short]}")
