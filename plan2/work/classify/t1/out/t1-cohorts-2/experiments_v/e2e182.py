import csv, io, os, sys, tempfile
sys.path.insert(0, os.getcwd())
from pathlib import Path
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import run_diagnosis, DiagnoseRequest
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

files = dict(file_set("B"))
reader = csv.DictReader(io.StringIO(files["retention"].read_text()))
out = io.StringIO()
w = csv.DictWriter(out, fieldnames=[*reader.fieldnames, "country"], lineterminator="\n")
w.writeheader()
for row in reader:
    w.writerow({**row, "country": "all"})
    if row["platform"] == "all":
        s = int(row["cohort_size"]); ds = round(0.7 * s)
        k = int(row["retained"]) if row["retained"] else None
        dk = round(0.7 * k) if k is not None else ""
        w.writerow({**row, "platform": "all", "country": "DE", "cohort_size": ds, "retained": dk})
        w.writerow({**row, "platform": "all", "country": "US", "cohort_size": s - ds, "retained": (k - dk) if k is not None else ""})
tmp = Path(tempfile.mkdtemp())
(tmp / "retention.csv").write_text(out.getvalue())
files["retention"] = tmp / "retention.csv"
req = DiagnoseRequest(paths=files, current="2026-11-23..2026-11-29", base="2026-11-16..2026-11-22", no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
try:
    result = run_diagnosis(req)
    print("status", result.status, [q.text[:120] for q in result.questions])
    if result.diagnosis:
        rows = [(e.location, e.text) for e in result.diagnosis.ledger if "segment_sum" in str(e.location) or "absent_row" in str(e.location)]
        print(len(rows)); [print(r) for r in rows[:8]]
except Exception as e:
    print("raised", type(e).__name__, e)
