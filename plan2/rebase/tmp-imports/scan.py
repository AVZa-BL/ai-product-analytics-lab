import ast, sys, collections
from pathlib import Path
root = Path(sys.argv[1])
rows = collections.defaultdict(list)
for folder in ("src", "tests"):
    for p in sorted((root/folder).rglob("*.py")):
        t = ast.parse(p.read_text())
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module and (n.module == "analyst_iv" or n.module.startswith("analyst_iv.")):
                for a in n.names:
                    rows[(n.module, a.name)].append(f"{p.relative_to(root)}:{n.lineno}")
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == "analyst_iv" or a.name.startswith("analyst_iv."):
                        rows[(a.name, "<import>")].append(f"{p.relative_to(root)}:{n.lineno}")
for k in sorted(rows):
    print(k[0], k[1], len(rows[k]), rows[k][:3])
print(len(rows), "distinct;", sum(len(v) for v in rows.values()), "name uses")
