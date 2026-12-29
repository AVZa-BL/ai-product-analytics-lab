import ast, re, sys
from pathlib import Path
root = Path(sys.argv[1])
files = list((root/'tests').rglob('*.py')) + list((root/'src').rglob('*.py'))
text = {f: f.read_text() for f in files}
alltext = '\n'.join(text.values())
for f in sorted((root/'tests').rglob('*.py')):
    if f.name.startswith('test_') and 'case' not in f.parts: 
        # only module-level non-test names in test files too (helpers)
        pass
    tree = ast.parse(text[f])
    for n in tree.body:
        names = []
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            names = [n.name]
        elif isinstance(n, ast.Assign):
            names = [t.id for t in n.targets if isinstance(t, ast.Name)]
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            names = [n.target.id]
        for nm in names:
            if nm.startswith('test_') or nm.startswith('__') or nm in ('pytestmark',): continue
            if getattr(n, 'decorator_list', None) and any('fixture' in ast.dump(d) for d in n.decorator_list): continue
            cnt = len(re.findall(r'\b%s\b' % re.escape(nm), alltext))
            if cnt <= 1:
                print(f.relative_to(root), n.lineno, nm)
