import ast, sys, pathlib, collections, hashlib
root = pathlib.Path(sys.argv[1])
sig = collections.defaultdict(list)
class Norm(ast.NodeTransformer):
    def visit_Constant(self, n): return ast.Constant(value=type(n.value).__name__)
    def visit_Name(self, n): return n
def sigof(fn):
    body = [Norm().visit(ast.parse(ast.unparse(s)).body[0]) for s in fn.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
    return hashlib.md5('|'.join(ast.dump(b, annotate_fields=False) for b in body).encode()).hexdigest(), len(body)
for p in sorted((root/sys.argv[2]).glob('*.py')):
    tree = ast.parse(p.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if node.name.startswith('test_') or True:
                size = node.end_lineno-node.lineno+1
                if size < 6: continue
                h, n = sigof(node)
                sig[h].append((p.name, node.name, node.lineno, size))
for h, v in sig.items():
    if len(v) > 1:
        print(len(v), v[:6])
