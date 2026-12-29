import ast, sys, pathlib, collections, re
root = pathlib.Path(sys.argv[1]); tests = root/'tests'
helpers = ['recipes.py','rules_harness.py','case_data.py','blanks.py','word.py','schemas.py','conftest.py']
alltext = {p: p.read_text() for p in list(tests.rglob('*.py'))+list((root/'src').rglob('*.py'))}
ref = collections.Counter()
for p,t in alltext.items():
    tree = ast.parse(t)
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load): ref[n.id]+=1
        elif isinstance(n, ast.Attribute): ref[n.attr]+=1
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: ref[a.name]+=1
        elif isinstance(n, ast.Constant) and isinstance(n.value,str): 
            for w in re.findall(r'[A-Za-z_]\w*', n.value): pass
for h in helpers:
    p = tests/h
    tree = ast.parse(p.read_text())
    for node in tree.body:
        names=[]
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)): names=[node.name]
        elif isinstance(node,ast.Assign): names=[t.id for t in node.targets if isinstance(t,ast.Name)]
        elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name): names=[node.target.id]
        for n in names:
            if ref[n]==0 and not n.startswith('test_'): print(h, node.lineno, n, ref[n])
