import ast, pathlib, collections
root = pathlib.Path("src/analyst_iv_diagnose")
shapes = collections.Counter()
for p in list(root.rglob("*.py")) + list(pathlib.Path("tests").rglob("*.py")):
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            if name == "InputError":
                shapes[(len(n.args), tuple(sorted(k.arg for k in n.keywords)), any(isinstance(a, ast.Starred) for a in n.args))] += 1
        if isinstance(n, ast.ClassDef) and any(getattr(b, "id", None) == "InputError" for b in n.bases):
            print("subclass", p, n.name)
print(shapes)
