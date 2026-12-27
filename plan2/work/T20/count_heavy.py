import ast, sys
src = open(sys.argv[1]).read()
tree = ast.parse(src)
consts = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        v = node.value
        if isinstance(v, (ast.List, ast.Tuple)):
            consts[node.targets[0].id] = len(v.elts)
        elif isinstance(v, ast.ListComp):
            consts[node.targets[0].id] = "comp"
def size(arg):
    if isinstance(arg, (ast.List, ast.Tuple)):
        return len(arg.elts)
    if isinstance(arg, ast.Name):
        return consts.get(arg.id, "?")
    return "?"
total = 0
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
        sizes = []
        for d in node.decorator_list:
            if isinstance(d, ast.Call) and getattr(d.func, "attr", "") == "parametrize":
                sizes.append(size(d.args[1]))
        print(node.lineno, node.name[:100], sizes)
