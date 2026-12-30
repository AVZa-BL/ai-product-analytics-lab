import json
from analyst_iv.proposers import ReplayProposer
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import LEDGER_CHARACTERS, DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
saved = json.load(open("tests/replays/clean.json"))
print("limit", LEDGER_CHARACTERS)
for name in ("B", "C"):
    files = file_set(name)
    req = DiagnoseRequest(paths=files, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
    nm = prepare(DiagnoseRequest(paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)).ledger
    asked = ReplayProposer({"mapping": saved["mapping"]})
    quotes, _ = run_premise(prepare(req).inputs.ledger, asked, metric="Daily active players", max_repairs=DEFAULT_MAX_REPAIRS)
    run = prepare(req, quotes)
    print(name, "before the premise: entries", len(nm.entries), "chars", len(nm.render()), "| draft call (clean replay premise): entries", len(run.ledger.entries), "chars", len(run.ledger.render()))
