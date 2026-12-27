import ast, sys, pathlib, collections
root = pathlib.Path(sys.argv[1])
rows = collections.defaultdict(list)
for sub in ("src", "tests"):
    for f in sorted((root/sub).rglob("*.py")):
        t = ast.parse(f.read_text())
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and n.module and (n.module == "analyst_iv" or n.module.startswith("analyst_iv.")):
                for a in n.names:
                    rows[(n.module, a.name)].append((sub, str(f.relative_to(root)), n.lineno))
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == "analyst_iv" or a.name.startswith("analyst_iv."):
                        rows[(a.name, "<module>")].append((sub, str(f.relative_to(root)), n.lineno))
for k, v in sorted(rows.items()):
    s = [x for x in v if x[0]=="src"]; t = [x for x in v if x[0]=="tests"]
    print(f"{k[0]}.{k[1]}  src={len(s)} tests={len(t)}")
    for x in v: print("    ", x[1], x[2])
