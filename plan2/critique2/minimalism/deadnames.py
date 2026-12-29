import ast, sys, re, pathlib, collections
root = pathlib.Path(sys.argv[1])
src = root/'src'/'analyst_iv_diagnose'
tests = root/'tests'
srcfiles = sorted(src.rglob('*.py'))
testfiles = sorted(tests.rglob('*.py'))
def read(p): return p.read_text()
srctext = {p: read(p) for p in srcfiles}
testtext = {p: read(p) for p in testfiles}
# also data json files
datatext = ''.join(read(p) for p in tests.rglob('*.json'))
words = lambda t: collections.Counter(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', t))
srcwords = {p: words(t) for p,t in srctext.items()}
testwords = collections.Counter()
for t in testtext.values(): testwords.update(words(t))
allsrc = collections.Counter()
for w in srcwords.values(): allsrc.update(w)
out=[]
for p, t in srctext.items():
    tree = ast.parse(t)
    for node in tree.body:
        names=[]
        if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): names=[node.name]
        elif isinstance(node,ast.Assign):
            for tg in node.targets:
                if isinstance(tg,ast.Name): names.append(tg.id)
        elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name): names=[node.target.id]
        for n in names:
            if n in ('__all__','__version__'): continue
            # references in src outside the defining occurrence: total count in all src minus 1 (the definition)
            total = allsrc[n]
            # count in own file: definition counted once; other references
            uses_src = total - 1
            uses_test = testwords[n]
            if uses_src <= 0:
                out.append((p.relative_to(src).as_posix(), n, node.lineno, uses_src, uses_test))
            elif False: pass
for o in out: print(o)
