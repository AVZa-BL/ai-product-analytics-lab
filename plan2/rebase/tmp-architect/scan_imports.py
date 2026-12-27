"""List every import of analyst_iv in a tree (src and tests): file:line, module, names."""
import ast, sys, pathlib, collections
root = pathlib.Path(sys.argv[1])
rows = []
for path in sorted(root.rglob("*.py")):
    if any(p in path.parts for p in (".venv", "__pycache__", "tmp", "case")) and "tests/case" not in str(path):
        pass
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as e:
        print("SYNTAX", path, e); continue
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and (node.module == "analyst_iv" or node.module.startswith("analyst_iv.")):
            rows.append((str(path.relative_to(root)), node.lineno, node.module, tuple(a.name for a in node.names)))
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name == "analyst_iv" or a.name.startswith("analyst_iv."):
                    rows.append((str(path.relative_to(root)), node.lineno, a.name, ("<module>",)))
for r in rows:
    print(r)
print("TOTAL", len(rows))
names = collections.Counter()
for f, l, m, ns in rows:
    for n in ns:
        names[f"{m}.{n}"] += 1
for k, v in sorted(names.items()):
    print(v, k)
