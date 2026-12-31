import ast, sys, pathlib, collections
root = pathlib.Path(sys.argv[1])
shapes = collections.Counter()
odd = []
refs = []
for p in list(root.glob('src/**/*.py')) + list(root.glob('tests/**/*.py')):
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            if name and 'InputError' in name or (name and name.endswith('Error') and False):
                shape = (len(n.args), tuple(k.arg for k in n.keywords), any(isinstance(a, ast.Starred) for a in n.args))
                shapes[shape] += 1
                if shape[0] != 1 or shape[2] or any(k.arg != 'problems' for k in n.keywords):
                    odd.append((str(p), n.lineno, shape))
        if isinstance(n, ast.ClassDef):
            for b in n.bases:
                if 'InputError' in ast.dump(b):
                    odd.append((str(p), n.lineno, 'subclass'))
        if isinstance(n, ast.Attribute) and n.attr in ('args', '__reduce__', '__cause__', 'with_traceback') :
            refs.append((str(p), n.lineno, n.attr))
print(shapes)
print('odd', odd)
print('attr refs', [r for r in refs if 'src' in r[0]])
