import ast, sys, pathlib
names = {"AdditiveRow","AdditiveSplit","RatioRow","RatioSplit","TotalEffects","FunnelStep","Movement","Analysis"}
root = pathlib.Path(sys.argv[1])
for p in sorted(root.rglob("*.py")):
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Call):
            f = n.func
            nm = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            if nm in names:
                print(p.name, n.lineno, nm, "positional=%d" % len(n.args), "starargs=%s" % any(isinstance(k, ast.Starred) for k in n.args), "kwargs**=%s" % any(k.arg is None for k in n.keywords))
        # attribute stores / deletes / any hash-ish
        if isinstance(n, (ast.Attribute,)) and isinstance(n.ctx, (ast.Store, ast.Del)):
            v = n.value
            if not (isinstance(v, ast.Name) and v.id == "self"):
                print("STORE", p.name, n.lineno, ast.unparse(n))
        if isinstance(n, ast.ClassDef):
            for b in n.bases:
                if isinstance(b, ast.Name) and b.id in names: print("SUBCLASS", p.name, n.lineno, n.name)
        if isinstance(n, ast.Match): print("MATCH", p.name, n.lineno)
        if isinstance(n, ast.MatchClass): print("MATCHCLASS", p.name, n.lineno)
