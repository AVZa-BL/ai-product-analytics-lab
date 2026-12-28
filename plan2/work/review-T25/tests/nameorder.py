import re,ast,os
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=base+'sandbox2/analyst-iv-diagnose/'
quotes={}
for t in range(0,26):
    txt=open(f'{base}sections/T{t:02d}.md').read()
    for m in re.finditer(r'<!-- file: ([^\n]+?) -->\n(`{3,4})(\w*)\n(.*?)\n\2',txt,re.S):
        f=m.group(1).replace('analyst-iv-diagnose/','')
        quotes.setdefault(f,[]).append((t,m.group(4)))
def state(f,t):
    """source of file f as of task t: latest quote with tt<=t; else the sandbox file if unquoted"""
    qs=[(tt,c) for tt,c in quotes.get(f,[]) if tt<=t]
    if qs: return qs[-1][1]
    if f in quotes: return None   # not yet created
    p=proj+f
    return open(p).read() if os.path.exists(p) else None
def defined(src):
    names=set()
    try: tree=ast.parse(src)
    except SyntaxError as e:
        print('SYNTAX in quoted block:',e.msg,e.lineno, src[:80].replace(chr(10),' | ')); return set()
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): names.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                for x in ast.walk(tg):
                    if isinstance(x,ast.Name): names.add(x.id)
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names.add(n.target.id)
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: names.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.If,ast.Try)):
            for x in ast.walk(n):
                if isinstance(x,(ast.FunctionDef,ast.ClassDef)): names.add(x.name)
                if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store): names.add(x.id)
    return names
def modfile(mod):
    if mod.startswith('analyst_iv_diagnose'): p='src/'+mod.replace('.','/')
    elif mod.startswith('tests'): p=mod.replace('.','/')
    else: return None
    for c in (p+'.py',p+'/__init__.py'):
        if c in quotes or os.path.exists(proj+c): return c
    return None
bad=0
for t in range(18,26):
    for f,codes in quotes.items():
        for tt,code in codes:
            if tt!=t or not f.endswith('.py'): continue
            tree=ast.parse(code)
            for n in ast.walk(tree):
                if isinstance(n,ast.ImportFrom) and n.module:
                    mf=modfile(n.module)
                    if mf is None: continue
                    s=state(mf,t)
                    if s is None:
                        print(f'T{t} {f}: imports from {n.module} which does not exist at T{t}'); bad+=1; continue
                    d=defined(s)
                    for a in n.names:
                        if a.name=='*': continue
                        if a.name not in d:
                            sub=modfile(n.module+'.'+a.name)
                            if sub: continue
                            print(f'T{t} {f}: from {n.module} import {a.name} -- not defined in {mf} as of T{t}'); bad+=1
print('bad',bad)
