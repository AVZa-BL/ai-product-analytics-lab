import ast, sys, pathlib
root = pathlib.Path(sys.argv[1])
names = {"Sentence","Expect","DraftReport","Dropped","ClosedSets","SectionRule"}
for base in ("src","tests"):
    for p in sorted((root/base).rglob("*.py")):
        t = ast.parse(p.read_text())
        for n in ast.walk(t):
            if isinstance(n, ast.Match):
                print("MATCH", p, n.lineno)
            if isinstance(n, ast.Call) and isinstance(n.func,(ast.Name,ast.Attribute)):
                nm = n.func.id if isinstance(n.func,ast.Name) else n.func.attr
                if nm in names and n.args:
                    print("POSITIONAL", p, n.lineno, nm, len(n.args))
                if nm in names and any(k.arg is None for k in n.keywords):
                    print("STARSTAR", p.relative_to(root), n.lineno, nm)
            if isinstance(n, (ast.Attribute,)) and isinstance(n.ctx, ast.Store) and p.parts[-3:-1]!=("tests",):
                if base=="src" and not (isinstance(n.value, ast.Name) and n.value.id=="self"):
                    print("ATTRSTORE", p.relative_to(root), n.lineno, ast.unparse(n))
