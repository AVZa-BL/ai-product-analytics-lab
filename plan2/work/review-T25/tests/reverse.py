import re,ast
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
proj=base+'sandbox2/analyst-iv-diagnose/'
owner={18:['test_harness','test_rules','test_verify_evidence'],19:['test_figures','test_verify_figures'],20:['test_each_form','test_verify_claims'],21:['test_claims_b'],22:['test_table_72','test_verify_binding'],23:['test_verify_gates','test_verify_reasons'],24:['test_report_sections','test_report'],25:['test_verify','test_tamper','test_end_to_end','test_cli']}
for t,files in owner.items():
    sec=open(f'{base}sections/T{t}.md').read()
    for f in files:
        tree=ast.parse(open(f'{proj}tests/{f}.py').read())
        for n in tree.body:
            if isinstance(n,ast.FunctionDef) and n.name.startswith('test_'):
                if f'`{n.name}' not in sec:
                    print(f'T{t} {f}.py: {n.name} (line {n.lineno}) not named in the section prose')
