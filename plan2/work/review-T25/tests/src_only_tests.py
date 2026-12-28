"""Names of src modules that are used only by tests (no use in src beyond their own definition)."""
import ast, re, sys, pathlib
root = pathlib.Path(sys.argv[1])
src = list((root/'src').rglob('*.py'))
tests = list((root/'tests').rglob('*.py'))
T = {p:p.read_text() for p in src+tests}
for p in src:
    tree = ast.parse(T[p])
    names=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names.append((n.name,n.lineno))
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): names.append((t.id,n.lineno))
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names.append((n.target.id,n.lineno))
    for name,line in names:
        if name in('__all__','__version__'): continue
        pat=re.compile(r'\b'+re.escape(name)+r'\b')
        own=len(pat.findall(T[p]))
        other_src=sum(len(pat.findall(T[q])) for q in src if q!=p)
        in_tests=sum(len(pat.findall(T[q])) for q in tests)
        if own<=1 and other_src==0:
            print(f'{p.relative_to(root)}:{line}: {name}  tests refs={in_tests}')
