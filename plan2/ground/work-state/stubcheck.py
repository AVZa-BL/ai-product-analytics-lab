"""Every import a contract stub writes: does the built tree (or the stub of a module not yet built) define the name?"""
import ast, json, re, sys
from pathlib import Path
P=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2')
BUILT=P/'ground/ref/analyst-iv-diagnose/src/analyst_iv_diagnose'
STUB=P/'contract/src/analyst_iv_diagnose'
OWNED={'errors','ledger','problems','repair','fence','vocab','readers.text','readers.docx'}
def defined(path):
    names=set()
    for node in ast.parse(path.read_text()).body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): names.add(node.name)
        elif isinstance(node,ast.Assign):
            for t in node.targets:
                if isinstance(t,ast.Name): names.add(t.id)
        elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name): names.add(node.target.id)
        elif isinstance(node,(ast.Import,ast.ImportFrom)):
            for a in node.names: names.add((a.asname or a.name).split('.')[0])
        elif node.__class__.__name__=='TypeAlias': names.add(node.name.id)
    return names
def mod_path(root,mod):
    p=root.joinpath(*mod.split('.'))
    if p.with_suffix('.py').is_file(): return p.with_suffix('.py')
    if (p/'__init__.py').is_file(): return p/'__init__.py'
rows=[]
for f in sorted(STUB.rglob('*.py')):
    importer=str(f.relative_to(STUB).with_suffix(''))
    for node in ast.walk(ast.parse(f.read_text())):
        if not isinstance(node,ast.ImportFrom) or node.level: continue
        m=node.module or ''
        if m.startswith('analyst_iv_diagnose'):
            sub=m.removeprefix('analyst_iv_diagnose').lstrip('.')
        elif m.startswith('analyst_iv.') and m.removeprefix('analyst_iv.') in OWNED:
            sub=m.removeprefix('analyst_iv.')
        else:
            continue
        if not sub:
            for a in node.names:
                rows.append((importer,node.lineno,'(package)',a.name,'built' if mod_path(BUILT,a.name) else 'not built'))
            continue
        bp=mod_path(BUILT,sub)
        sp=mod_path(STUB,sub)
        for a in node.names:
            if bp:
                v='ok' if a.name in defined(bp) else 'MISSING in built'
                # if name is a class-level thing? no
            elif sp:
                v='module not built (stub has it)' if a.name in defined(sp) else 'not in stub either'
            else:
                v='no such module'
            rows.append((importer,node.lineno,sub,a.name,v))
json.dump(rows,open(sys.argv[1],'w'),indent=1)
for r in rows:
    if r[4]!='ok': print(r)
print(len(rows),'imports checked;',sum(1 for r in rows if r[4]=='ok'),'ok')
