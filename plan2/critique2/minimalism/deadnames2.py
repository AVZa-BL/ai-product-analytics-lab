import ast, sys, pathlib, collections
root = pathlib.Path(sys.argv[1])
src = root/'src'/'analyst_iv_diagnose'
tests = root/'tests'
def refs(path):
    tree = ast.parse(path.read_text())
    c = collections.Counter()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name): c[n.id]+=1
        elif isinstance(n, ast.Attribute): c[n.attr]+=1
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: c[a.name]+=1
        elif isinstance(n, ast.Constant) and isinstance(n.value,str) and n.value.isidentifier(): c['str:'+n.value]+=1
    return c
srcref = {p: refs(p) for p in src.rglob('*.py')}
testref = collections.Counter()
for p in tests.rglob('*.py'): testref.update(refs(p))
allsrc = collections.Counter()
for c in srcref.values(): allsrc.update(c)
res=[]
for p in sorted(src.rglob('*.py')):
    tree = ast.parse(p.read_text())
    def defs(body, prefix=''):
        for node in body:
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
                yield prefix+node.name, node.name, node.lineno
                if isinstance(node, ast.ClassDef):
                    for sub in node.body:
                        if isinstance(sub, ast.FunctionDef) and not (sub.name.startswith('__') and sub.name.endswith('__')):
                            yield prefix+node.name+'.'+sub.name, sub.name, sub.lineno
            elif isinstance(node,ast.Assign):
                for tg in node.targets:
                    if isinstance(tg,ast.Name): yield prefix+tg.id, tg.id, node.lineno
            elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name):
                yield prefix+node.target.id, node.target.id, node.lineno
    for full, n, ln in defs(tree.body):
        # references: Name/Attribute loads in src (ast), minus definitions? Name store counted too for assigns; approximate: count Load only
        pass
# Load-only counting
def loads(path):
    tree = ast.parse(path.read_text()); c=collections.Counter()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load): c[n.id]+=1
        elif isinstance(n, ast.Attribute): c[n.attr]+=1
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: c[a.name]+=1
        elif isinstance(n, ast.Constant) and isinstance(n.value,str): c['str:'+n.value]+=1
    return c
srcl = collections.Counter(); 
for p in src.rglob('*.py'): srcl.update(loads(p))
testl = collections.Counter()
for p in tests.rglob('*.py'): testl.update(loads(p))
for p in sorted(src.rglob('*.py')):
    tree = ast.parse(p.read_text())
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
            n = node.name
            if n.startswith('__') and n.endswith('__'): continue
            if srcl[n]==0 and srcl['str:'+n]==0:
                print(f"{p.relative_to(src)}:{node.lineno} {type(node).__name__} {n}  tests={testl[n]}")
        elif isinstance(node, ast.Assign) and node in tree.body:
            for tg in node.targets:
                if isinstance(tg,ast.Name) and srcl[tg.id]==0 and srcl['str:'+tg.id]==0 and tg.id not in ('__all__',):
                    print(f"{p.relative_to(src)}:{node.lineno} const {tg.id}  tests={testl[tg.id]}")
