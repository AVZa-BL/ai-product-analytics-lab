import ast, sys
from pathlib import Path
def top(path):
    names={}
    t=ast.parse(Path(path).read_text())
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): names[n.name]="def"
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): names[x.id]="assign"
                elif isinstance(x,ast.Tuple):
                    for e in x.elts:
                        if isinstance(e,ast.Name): names[e.id]="assign"
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names[n.target.id]="assign"
        elif isinstance(n,ast.TypeAlias): names[n.name.id]="typealias"
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: names[(a.asname or a.name).split(".")[0]]="import"
    return names
if __name__=="__main__":
    mod=Path(sys.argv[1]); want=sys.argv[2:]
    d=top(mod)
    for w in want:
        print(f"{mod.name}: {w}: {d.get(w,'MISSING')}")
