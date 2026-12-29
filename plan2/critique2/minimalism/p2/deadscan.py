import ast,sys,re,pathlib,collections
root=pathlib.Path(sys.argv[1])
src=root/'src/analyst_iv_diagnose'
tests=root/'tests'
mods=sys.argv[2:]
allsrc={p:p.read_text() for p in src.rglob('*.py')}
alltests={p:p.read_text() for p in tests.rglob('*.py')}
def words(t): return collections.Counter(re.findall(r'[A-Za-z_][A-Za-z_0-9]*',t))
sw={p:words(t) for p,t in allsrc.items()}
tw={p:words(t) for p,t in alltests.items()}
for m in mods:
    p=src/m
    tree=ast.parse(allsrc[p])
    names=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            names.append((n.name,n.lineno))
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):
            names.append((n.target.id,n.lineno))
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): names.append((t.id,n.lineno))
    for name,ln in names:
        if name.startswith('__'): continue
        # uses in src outside definition line: count occurrences in all src minus 1 for def
        s_total=sum(c[name] for c in sw.values())
        s_own=sw[p][name]
        s_other=s_total-s_own
        t_total=sum(c[name] for c in tw.values())
        own_extra=s_own-1
        if s_other==0 and own_extra<=0:
            print(f"{m}:{ln} {name}: src_other={s_other} own_uses={own_extra} tests={t_total}")
