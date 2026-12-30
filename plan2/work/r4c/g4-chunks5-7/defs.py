import ast, sys
def defs(p):
    t = ast.parse(open(p, encoding="utf-8").read())
    out = []
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): out.append(n.name)
        elif isinstance(n, ast.Assign):
            for x in n.targets:
                if isinstance(x, ast.Name): out.append(x.id)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name): out.append(n.target.id)
    return out
heavy = defs(sys.argv[1]); mine = set(defs(sys.argv[2])) | set(defs(sys.argv[3]))
gone = [d for d in heavy if d not in mine]
print(len(heavy), "heavy defs;", len(gone), "not in report.py or tables.py here")
print(", ".join(gone))
