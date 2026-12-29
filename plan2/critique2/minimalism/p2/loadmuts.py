import ast, json, sys
from pathlib import Path
def load(path, name, order):
    src = Path(path).read_text()
    tree = ast.parse(src)
    ns = {'Path': Path}
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            tg = n.targets[0].id
            if tg == name:
                val = eval(compile(ast.Expression(n.value), path, 'eval'), ns)
                break
            try:
                ns[tg] = eval(compile(ast.Expression(n.value), path, 'eval'), ns)
            except Exception:
                pass
    out = []
    for t in val:
        d = dict(zip(order, t))
        f = d['file']
        f = f.replace('src/analyst_iv_diagnose/', '')
        out.append({'desc': d['desc'], 'file': f, 'old': d['old'], 'new': d['new']})
    return out
if __name__ == '__main__':
    path, name, order, out = sys.argv[1:5]
    m = load(path, name, order.split(','))
    json.dump(m, open(out, 'w'), indent=1)
    print(len(m), 'mutants ->', out)
