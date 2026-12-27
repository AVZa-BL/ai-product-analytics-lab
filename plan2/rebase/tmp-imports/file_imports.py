import ast, sys
from pathlib import Path
def imps(path):
    out=[]
    t=ast.parse(Path(path).read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom):
            m=("."*n.level)+(n.module or "")
            out.append((n.lineno, m, [a.name for a in n.names]))
        elif isinstance(n, ast.Import):
            for a in n.names: out.append((n.lineno, a.name, ["<import>"]))
    return sorted(out)
for p in sys.argv[1:]:
    print("##",p)
    for ln,m,names in imps(p):
        if m.startswith("analyst_iv") or m.startswith(".") or m.startswith("tests"):
            print(f"  {ln}: {m} :: {', '.join(names)}")
