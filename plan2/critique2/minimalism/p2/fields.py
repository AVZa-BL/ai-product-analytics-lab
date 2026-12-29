import ast,sys,re,pathlib
root=pathlib.Path(sys.argv[1])
src=root/'src/analyst_iv_diagnose'
tests=root/'tests'
mods=sys.argv[2:]
srcfiles={p:p.read_text() for p in src.rglob('*.py')}
testfiles={p:p.read_text() for p in tests.rglob('*.py')}
def attr_uses(name, files):
    n=0
    for p,t in files.items():
        n+=len(re.findall(r'\.'+re.escape(name)+r'\b',t))
    return n
for m in mods:
    tree=ast.parse((src/m).read_text())
    for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
        for st in cls.body:
            if isinstance(st,ast.AnnAssign) and isinstance(st.target,ast.Name):
                f=st.target.id
                s=attr_uses(f,srcfiles); t=attr_uses(f,testfiles)
                if s==0:
                    print(f"{m}:{cls.name}.{f} src-attr-uses={s} test-attr-uses={t}")
