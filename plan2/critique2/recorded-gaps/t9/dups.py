import ast, sys, collections, pathlib
files = "test_verify_figures test_figures test_report test_retention_pipeline test_rank test_cohorts test_draft test_gate_states test_report_sections test_verify_claims".split()
for name in files:
    p = pathlib.Path("copy/tests")/f"{name}.py"
    tree = ast.parse(p.read_text())
    bodies = collections.defaultdict(list)
    n_tests = 0; rows = 0; duprows = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            n_tests += 1
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0],'value',None), ast.Constant): body = body[1:]
            key = "".join(ast.dump(b) for b in body)
            bodies[key].append(node.name)
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and getattr(dec.func, "attr", "") == "parametrize" and len(dec.args) >= 2 and isinstance(dec.args[1], (ast.List, ast.Tuple)):
                    seen = collections.Counter(ast.dump(e) for e in dec.args[1].elts)
                    rows += len(dec.args[1].elts)
                    for k, c in seen.items():
                        if c > 1: duprows.append((node.name, c))
    same = [v for v in bodies.values() if len(v) > 1]
    print(f"{name}: tests {n_tests}, literal parametrize rows {rows}, identical-body groups {same[:3]}, duplicate rows {duprows[:3]}")
