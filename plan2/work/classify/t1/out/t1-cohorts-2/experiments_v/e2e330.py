import csv, io, os, sys, tempfile
sys.path.insert(0, os.getcwd())
from pathlib import Path
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import run_diagnosis, DiagnoseRequest
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

files = dict(file_set("B"))
reader = csv.DictReader(io.StringIO(files["retention"].read_text()))
out = io.StringIO()
w = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator="\n")
w.writeheader()
for row in reader:
    if row["platform"] == "Android" and row["cohort_start"] < "2026-11-23":
        row = {**row, "cohort_size": "0", "retained": "0"}
    w.writerow(row)
tmp = Path(tempfile.mkdtemp())
(tmp / "retention.csv").write_text(out.getvalue())
files["retention"] = tmp / "retention.csv"
req = DiagnoseRequest(paths=files, current="2026-11-23..2026-11-29", base="2026-11-16..2026-11-22", no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
try:
    result = run_diagnosis(req)
    print("status", result.status, [q.text[:100] for q in result.questions])
    if result.diagnosis:
        inst = [(e.location, e.text) for e in result.diagnosis.ledger if "installs" in str(e.location)]
        print(len(inst), [t for t in inst if "Android" in str(t)][:4])
except Exception as e:
    print("raised", type(e).__name__, e)
