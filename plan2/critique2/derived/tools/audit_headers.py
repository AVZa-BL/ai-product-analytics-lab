import sys, re
sys.path.insert(0, '../../tools')
from pathlib import Path
import check_headers as ch
H=Path('s1tree_d9a69071/analyst-iv/src/analyst_iv'); M=Path('plan_tree/analyst-iv-diagnose/src/analyst_iv_diagnose')
pairs=[l.split() for l in """cli.py cli.py
draft.py draft.py
inputs.py inputs.py
quotes.py mapping.py
readers/table.py readers/csv.py
report.py report.py
tables.py report.py
errors.py errors.py
vocab.py vocab.py
fence.py fence.py
ledger.py ledger.py
problems.py problems.py
readers/text.py readers/text.py
repair.py repair.py
verify_evidence.py verify_evidence.py
figures.py figures.py
verify_figures.py verify_figures.py
verify_claims.py verify_claims.py
verify.py verify.py""".splitlines()]
for mine,theirs in pairs:
    ht=(H/theirs).read_text(); mt=(M/mine).read_text()
    head=ch.header(mt); hd=ch.definitions(ht); md=ch.definitions(mt)
    kept=[n for n,_ in ch.names(head,"Kept as written there")]
    adapted=ch.names(head,"Adapted here"); left=[n for n,_ in ch.names(head,"Left out here")]; new=[n for n,_ in ch.names(head,"New here")]
    kept_all = kept==["every other definition"]
    named=set(kept)|{n for n,_ in adapted}|{w for _,w in adapted}|set(left)|set(new)
    # heavy defs not accounted for
    unacc=[n for n in hd if n not in md and n not in left and n not in {w for _,w in adapted}]
    changed=[n for n in md if n in hd and md[n]!=hd[n] and n not in {a for a,_ in adapted} and n not in {w for _,w in adapted}]
    newundeclared=[n for n in md if n not in hd and n not in new and n not in {a for a,_ in adapted}]
    print(f"== {mine} <- {theirs}  (kept-all={kept_all}); lists: kept={len(kept)} adapted={len(adapted)} left={len(left)} new={len(new)}")
    print("   heavy defs missing here and not declared left-out/renamed:", unacc)
    print("   shared defs whose text differs and are not declared adapted:", changed)
    print("   defs here not in heavy and not declared new/adapted:", newundeclared[:40], "..." if len(newundeclared)>40 else "")
