import sys
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/safety")
COPY = ROOT/"copy/analyst-iv-diagnose"
sys.path.insert(0, str(COPY/"src")); sys.path.insert(0, str(COPY))
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.draft import closed_sets, build_request
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
import collections
case = ROOT/"work/case"
roles = {r: case/f for r,f in dict(header="header.md",brief="brief.md",breakdown="breakdown.csv",changelog="changelog.csv",retention="retention.csv",players="players.csv").items()}
req = DiagnoseRequest(paths=roles, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
run = prepare(req, None)
ledger = run.ledger
text = ledger.render()
print(len(ledger), len(text))
fam = collections.Counter(e.location.split("|")[0].split(" ")[0] for e in ledger)
print(fam)
lines = text.split("\n")
for l in lines[:12]: print(l[:200])
print("...")
for l in lines:
    if "[parsed]" in l: print(l[:250])
print("=====")
for e in ledger:
    if e.location.startswith(("event","line","coverage")):
        print(e.id, e.trust, e.label[:60], "|", e.text[:140], "|", e.file, "|", e.location[:100])
