import pickle, collections, re, ast, pathlib
ctx, files, arc_ctx = pickle.load(open('arcs.pkl','rb'))
def fileof(c):
    m = re.match(r'(tests\.[A-Za-z0-9_]+)\.', ctx[c]); return m.group(1)[6:] if m else None
PIPE = {'test_end_to_end','test_cli','test_diagnose','test_ratio_pipeline','test_planted_ratio','test_tamper'}
line_files = collections.defaultdict(set)
for (f,a,b), cs in arc_ctx.items():
    for c in cs:
        t = fileof(c)
        if not t: continue
        for ln in (a,b):
            if ln>0: line_files[(files[f],ln)].add(t)
# for each function def in src: executable lines covered by pipeline tests?
out=[]
for fid, path in files.items():
    if '/src/' not in path: continue
    src = pathlib.Path(path).read_text()
    tree = ast.parse(src)
    mod = path.split('analyst_iv_diagnose/')[1]
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            body_lines = {n.lineno for n in ast.walk(node) if hasattr(n,'lineno') and isinstance(n, ast.stmt) and n is not node}
            body_lines = {l for l in body_lines}
            covered_any = [l for l in body_lines if line_files.get((path,l))]
            if not covered_any: continue
            by_pipe = [l for l in body_lines if line_files.get((path,l)) and (line_files[(path,l)] & PIPE)]
            if not by_pipe:
                tf = set().union(*[line_files[(path,l)] for l in covered_any])
                out.append((mod, node.name, node.lineno, node.end_lineno-node.lineno+1, sorted(tf)))
tot=0
for mod,name,ln,size,tf in sorted(out):
    tot+=size
    print(f"{mod}:{ln} {name} ({size} lines) tests={tf}")
print(tot, 'lines in', len(out), 'functions never run by a pipeline test')
