import sys
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
case = Path(sys.argv[1])
paths = {r: case / f for r, f in (("header","header.md"),("brief","brief.md"),("breakdown","breakdown.csv"),("changelog","changelog.csv"),("retention","retention.csv"),("players","players.csv"))}
r = run_diagnosis(DiagnoseRequest(paths=paths, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS))
entries = r.diagnosis.ledger.entries
print("entries", len(entries))
long = [(e.id, e.trust, len(f"{e.label}: {e.text}" if e.label else e.text), e.location[:50]) for e in entries if len(f"{e.label}: {e.text}" if e.label else e.text) > 300]
print("longer than 300 as the report cuts them:", len(long))
for x in long: print(x)
