"""List top-level names (defs, classes, assignments) of test helper modules and src modules that
no other place references."""
import ast, re, sys, pathlib
root = pathlib.Path(sys.argv[1])
files = [p for p in list((root/'src').rglob('*.py'))+list((root/'tests').rglob('*.py'))]
texts = {p: p.read_text() for p in files}
def top_names(p):
    tree = ast.parse(texts[p])
    out=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):
            out.append((n.name,n.lineno))
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): out.append((t.id,n.lineno))
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):
            out.append((n.target.id,n.lineno))
    return out
which = sys.argv[2:]
for p in files:
    rel = p.relative_to(root)
    if which and not any(str(rel).endswith(w) for w in which): continue
    for name,line in top_names(p):
        if name.startswith('test_') or name in ('__all__','__version__','pytestmark'): continue
        pat = re.compile(r'\b'+re.escape(name)+r'\b')
        total_other = 0
        own = len(pat.findall(texts[p]))
        for q,t in texts.items():
            if q==p: continue
            total_other += len(pat.findall(t))
        if own<=1 and total_other==0:
            print(f'{rel}:{line}: {name}  (own refs {own}, other files {total_other})')
