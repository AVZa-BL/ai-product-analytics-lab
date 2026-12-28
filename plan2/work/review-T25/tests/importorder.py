import re,ast,os
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=base+'sandbox2/analyst-iv-diagnose/'
first={}
quotes={}
for t in range(0,26):
    txt=open(f'{base}sections/T{t:02d}.md').read()
    for m in re.finditer(r'<!-- file: ([^\n]+?) -->\n(`{3,4})(\w*)\n(.*?)\n\2',txt,re.S):
        f=m.group(1).replace('analyst-iv-diagnose/','')
        first.setdefault(f,t)
        quotes.setdefault(f,[]).append((t,m.group(4)))
def modfile(mod):
    if mod.startswith('analyst_iv_diagnose'):
        p='src/'+mod.replace('.','/')
    elif mod.startswith('tests'):
        p=mod.replace('.','/')
    else: return None
    for c in (p+'.py',p+'/__init__.py'):
        if c in first or os.path.exists(proj+c): return c
    return p+'.py'
for t in range(18,26):
    for f,codes in sorted(quotes.items()):
        for (tt,code) in codes:
            if tt!=t or not f.endswith('.py'): continue
            try: tree=ast.parse(code)
            except SyntaxError as e: print('syntax',f,e); continue
            for n in ast.walk(tree):
                mods=[]
                if isinstance(n,ast.ImportFrom) and n.module:
                    mods=[n.module]+[n.module+'.'+a.name for a in n.names]
                elif isinstance(n,ast.Import):
                    mods=[a.name for a in n.names]
                for mod in mods:
                    p=modfile(mod)
                    if p is None: continue
                    if p in first:
                        if first[p]>t: print(f'T{t} {f} imports {mod} -> {p} first created in T{first[p]}')
                    elif os.path.exists(proj+p):
                        pass # not quoted by a section: copies / base
                    elif mod.split('.')[-1][0].islower() and mod.count('.')>=1 and not any(os.path.exists(proj+modfile(mod.rsplit('.',1)[0])) for _ in [0]):
                        pass
print('done')
