import sys, pathlib
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
D=pathlib.Path(sys.argv[1]); setname=sys.argv[2]
core={"header":"header.md","brief":"brief.md","breakdown":"breakdown.csv","changelog":"changelog.csv"}
sets={"A":core,"B":core|{"retention":"retention.csv","players":"players.csv"},"C":core|{"retention":"retention6w.csv"}}
paths={r:D/f for r,f in sets[setname].items()}
req=DiagnoseRequest(paths=paths,current=None,base=None,no_model=True,max_repairs=2)
p=prepare(req)
print("questions",p.questions)
for e in p.ledger:
    print(e.id, e.location, "|", e.text, "|", e.value, e.unit)
