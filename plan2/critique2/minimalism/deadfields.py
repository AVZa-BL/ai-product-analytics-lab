import ast, sys, pathlib, collections
root = pathlib.Path(sys.argv[1])
src = list((root/'src').rglob('*.py')); tests = list((root/'tests').rglob('*.py'))
attr_src = collections.Counter(); attr_test = collections.Counter(); kw_src = collections.Counter()
asdict_used = False
for p in src:
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Attribute): attr_src[n.attr]+=1
        if isinstance(n, ast.keyword) and n.arg: kw_src[n.arg]+=1
        if isinstance(n, ast.Call) and getattr(n.func,'id',getattr(n.func,'attr',''))=='getattr' and len(n.args)>1 and isinstance(n.args[1], ast.Constant): attr_src[n.args[1].value]+=1
for p in tests:
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Attribute): attr_test[n.attr]+=1
        if isinstance(n, ast.keyword) and n.arg: attr_test['kw:'+n.arg]+=1
for p in src:
    t = ast.parse(p.read_text())
    for c in [n for n in ast.walk(t) if isinstance(n, ast.ClassDef)]:
        decos = [ast.unparse(d) for d in c.decorator_list]
        isdc = any('dataclass' in d for d in decos)
        isnt = any(ast.unparse(b) in ('NamedTuple','typing.NamedTuple') for b in c.bases)
        if not (isdc or isnt): continue
        for s in c.body:
            if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name):
                f = s.target.id
                if attr_src[f]==0:
                    print(f"{p.name}:{s.lineno} {c.name}.{f}  src_attr_reads=0 test_attr_reads={attr_test[f]} constructed_kw_src={kw_src[f]}")
