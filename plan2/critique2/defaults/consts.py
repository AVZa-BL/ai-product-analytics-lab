import ast, sys, pathlib
root = pathlib.Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose')
for p in sorted(root.rglob('*.py')):
    t = ast.parse(p.read_text())
    for n in t.body:
        tgt = None
        if isinstance(n, ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0], ast.Name):
            tgt = n.targets[0].id; val = n.value
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            tgt = n.target.id; val = n.value
        if tgt and tgt.lstrip('_').isupper():
            # only simple literals (int/float/str short)
            try:
                v = ast.literal_eval(val)
            except Exception:
                continue
            if isinstance(v,(int,float)) or (isinstance(v,str) and len(v)<60):
                print(f'{p.relative_to(root)}:{n.lineno}: {tgt} = {v!r}')
