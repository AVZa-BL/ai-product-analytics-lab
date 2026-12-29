"""MIN-01: the header-values dict of tables.mapping_block and report._header_values, compared as AST.
Usage: python3 dup_header.py <src/analyst_iv_diagnose folder>"""
import ast, sys
root = sys.argv[1]
def first_dict(path, func):
    tree = ast.parse(open(f"{root}/{path}").read())
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == func)
    d = next(n for n in ast.walk(fn) if isinstance(n, ast.Dict) and any(
        isinstance(k, ast.Constant) and k.value == "metric" for k in n.keys))
    # the retention and players branches that follow it
    tail = [n for n in fn.body if isinstance(n, ast.If)][:2]
    return d.lineno, d.end_lineno, ast.dump(d), [ast.dump(t) for t in tail]
a = first_dict("tables.py", "mapping_block")
b = first_dict("report.py", "_header_values")
print("tables.py", a[0], a[1], "report.py", b[0], b[1])
print("first dict identical:", a[2] == b[2], "| retention and players branches identical:", a[3] == b[3])
