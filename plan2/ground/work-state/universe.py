"""name -> [(origin, module, kind, line)] for built src, built tests (support), contract stubs, heavy src."""
import ast, json, re
from pathlib import Path
P=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2')
ROOTS={
 'built':P/'ground/ref/analyst-iv-diagnose/src/analyst_iv_diagnose',
 'built-tests':P/'ground/ref/analyst-iv-diagnose/tests',
 'stub':P/'contract/src/analyst_iv_diagnose',
 'heavy':P/'base/analyst-iv/src/analyst_iv',
 'main':P/'ground/ref/analyst-iv/src/analyst_iv',
}
def scan(origin,root):
    out={}
    def add(n,mod,kind,line): out.setdefault(n,[]).append((origin,mod,kind,line))
    files=[root] if root.is_file() else sorted(root.rglob('*.py'))
    for f in files:
        if '__pycache__' in f.parts or 'case' in f.parts and origin=='built-tests': continue
        mod=str(f.relative_to(root).with_suffix('')).replace('/','.')
        try: tree=ast.parse(f.read_text())
        except Exception: continue
        for node in tree.body:
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)): add(node.name,mod,'def',node.lineno)
            elif isinstance(node,ast.ClassDef):
                add(node.name,mod,'class',node.lineno)
                for it in node.body:
                    if isinstance(it,ast.AnnAssign) and isinstance(it.target,ast.Name): add(node.name+'.'+it.target.id,mod,'field',it.lineno)
                    elif isinstance(it,(ast.FunctionDef,ast.AsyncFunctionDef)): add(node.name+'.'+it.name,mod,'method',it.lineno)
                    elif isinstance(it,ast.Assign):
                        for t in it.targets:
                            if isinstance(t,ast.Name): add(node.name+'.'+t.id,mod,'member',it.lineno)
            elif isinstance(node,ast.Assign):
                for t in node.targets:
                    if isinstance(t,ast.Name): add(t.id,mod,'const',node.lineno)
            elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name): add(node.target.id,mod,'const',node.lineno)
            elif node.__class__.__name__=='TypeAlias': add(node.name.id,mod,'alias',node.lineno)
    return out
def universe():
    return {o:scan(o,r) for o,r in ROOTS.items()}
if __name__=='__main__':
    u=universe()
    json.dump(u,open(P/'ground/work-state/universe.json','w'))
    print({k:len(v) for k,v in u.items()})
