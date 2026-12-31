import os, sys, tempfile
sys.path.insert(0, os.getcwd())
from pathlib import Path
from tests.case_data import file_set, DAY_PAIR_FLAGS
from analyst_iv_diagnose.diagnose import run_diagnosis, DiagnoseRequest
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.test_cohorts import WEEK_HEAD, LAST_WEEK, THIS_WEEK

files = dict(file_set("day_pair"))
tmp = Path(tempfile.mkdtemp())
(tmp / "retention.csv").write_text(WEEK_HEAD + LAST_WEEK + THIS_WEEK)
files["retention"] = tmp / "retention.csv"
req = DiagnoseRequest(paths=files, current="2026-11-29", base="2026-11-22", no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
try:
    result = run_diagnosis(req)
    print("status", result.status, [q.text[:100] for q in result.questions])
    if result.diagnosis:
        print(len(result.diagnosis.ledger), [(e.location, e.text) for e in result.diagnosis.ledger if "retention" in str(e.location)][:3])
except Exception as e:
    print("raised", type(e).__name__, e)
