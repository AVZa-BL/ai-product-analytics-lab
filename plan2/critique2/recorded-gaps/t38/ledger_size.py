import sys
sys.path.insert(0,"copy")
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.premise import run_premise
from analyst_iv.proposers import ReplayProposer
import json
files = file_set("B")
req = DiagnoseRequest(paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
d = run_diagnosis(req).diagnosis
print("no_model: entries", len(d.ledger), "chars", len(d.ledger.render()))
# with a premise from the clean replay
saved = json.load(open("copy/tests/replays/clean.json"))
req2 = DiagnoseRequest(paths=files, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
asked = ReplayProposer({"mapping": saved["mapping"]})
quotes, _ = run_premise(prepare(req2).inputs.ledger, asked, metric="Daily active players", max_repairs=DEFAULT_MAX_REPAIRS)
run = prepare(req2, quotes)
print("with premise: entries", len(run.ledger), "chars", len(run.ledger.render()))
for name in ("C",):
    f = file_set(name)
    d = run_diagnosis(DiagnoseRequest(paths=f, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)).diagnosis
    print("six-week set C no_model: entries", len(d.ledger), "chars", len(d.ledger.render()))
