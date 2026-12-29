import ast, re
from pathlib import Path
T1=Path('s1tree_d9a69071/analyst-iv/tests'); T2=Path('plan_tree/analyst-iv-diagnose/tests')
pairs=[('test_ledger','test_ledger'),('test_reader_text','test_reader_text'),('test_reader_csv','test_reader_table'),('test_inputs','test_inputs'),('test_fence','test_fence'),('test_repair','test_repair'),('test_report','test_report'),('test_cli','test_cli'),('test_draft','test_draft'),('test_verify_evidence','test_verify_evidence'),('test_verify_figures','test_verify_figures'),('test_verify_claims','test_verify_claims'),('test_verify','test_verify'),('test_figures','test_figures'),('test_reader_docx','test_reader_docx'),('test_mapping','test_quotes')]
def funcs(p):
    t=ast.parse(p.read_text()); return [n.name for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
def ids(p): return set(re.findall(r'id="([^"]+)"',p.read_text()))
print(f"{'slice1 test':24s} {'s1 fn':>5s} {'s2 fn':>5s} {'same-name fn':>12s} {'s1 ids':>6s} {'s2 ids':>6s} {'same ids':>8s}")
for a,b in pairs:
    fa,fb=funcs(T1/f'{a}.py'),funcs(T2/f'{b}.py'); ia,ib=ids(T1/f'{a}.py'),ids(T2/f'{b}.py')
    print(f"{a:24s} {len(set(fa)):5d} {len(set(fb)):5d} {len(set(fa)&set(fb)):12d} {len(ia):6d} {len(ib):6d} {len(ia&ib):8d}")
