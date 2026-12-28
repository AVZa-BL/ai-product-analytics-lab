import ast, json, glob, collections, sys
proj='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/'
files=['test_harness','test_rules','test_verify_evidence','test_figures','test_verify_figures','test_each_form','test_verify_claims','test_claims_b','test_table_72','test_verify_binding','test_verify_gates','test_verify_reasons','test_report_sections','test_verify','test_tamper','test_end_to_end','test_cli']
occ=collections.defaultdict(list)
for f in files:
    tree=ast.parse(open(proj+f'tests/{f}.py').read())
    # map each node to enclosing top-level function/def name
    for top in tree.body:
        name=getattr(top,'name','<module>')
        for n in ast.walk(top):
            if isinstance(n,ast.Constant) and isinstance(n.value,str) and len(n.value)>=int(sys.argv[1]):
                if n is getattr(top,'body',[None])[0].value if (hasattr(top,'body') and top.body and isinstance(top.body[0],ast.Expr)) else False: continue
                occ[n.value].append((f,name,n.lineno))
for p in glob.glob(proj+'tests/data/**/*.json',recursive=True):
    d=json.load(open(p))
    def walk(x):
        if isinstance(x,str):
            if len(x)>=int(sys.argv[1]): occ[x].append(('DATA:'+p.split('tests/data/')[1],'row',0))
        elif isinstance(x,dict):
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(d)
n=0
for s,l in occ.items():
    keys=set((a,b) for a,b,c in l)
    if len(keys)>=2:
        n+=1
        print(repr(s[:100]), sorted(keys)[:6])
print(n)
