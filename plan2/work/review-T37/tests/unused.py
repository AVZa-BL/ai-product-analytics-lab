import ast, sys, re, pathlib
root=pathlib.Path('.')
files=[p for p in list(root.glob('tests/**/*.py'))+list(root.glob('src/**/*.py'))]
texts={p:p.read_text() for p in files}
targets=sys.argv[1:]
for t in targets:
    p=pathlib.Path(t)
    tree=ast.parse(texts[p])
    names=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names.append(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): names.append(tg.id)
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names.append(n.target.id)
    for nm in names:
        if nm.startswith('test_') or nm.startswith('__'): continue
        cnt=0; where=set()
        pat=re.compile(r'\b'+re.escape(nm)+r'\b')
        for q,tx in texts.items():
            c=len(pat.findall(tx))
            if q==p: c-=1  # the definition itself
            if c>0:
                cnt+=c; where.add(str(q))
        if cnt==0: print('UNREFERENCED',t,nm)
        elif where<={str(p)} and cnt==0: print('SELF',t,nm)
