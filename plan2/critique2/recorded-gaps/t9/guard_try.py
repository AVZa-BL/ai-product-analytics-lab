import sys, csv, io, os
sys.path.insert(0, os.environ["GUARDDIR"]+"/src"); sys.path.insert(0, os.environ["GUARDDIR"])
from pathlib import Path
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.errors import InputError
from tests.case_data import file_set
files = file_set("B")
rows = list(csv.reader(open(files["retention"], newline="")))
head, body = rows[0], rows[1:]
hdr = None
def go(name, head, body):
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(head); w.writerows(body)
    p = Path(os.environ["GUARDDIR"]) / f"_{name}.csv"; p.write_text(out.getvalue())
    try:
        t = read_table(p.name, p.read_bytes())
        r = read_retention(t, hdr)
        print(f"{name}: read ok, segments {r.segment_columns}")
    except InputError as e:
        print(f"{name}: {str(e)[:210]}")
    finally:
        p.unlink()
go("baseline", head, body)
pct = [r + [f"{int(r[5]) / max(1,int(r[4])) * 100:.1f}" if r[5] else ""] for r in body]
go("pct-column-all-rows", head + ["retention_pct"], pct)
go("total-rows-only-plus-pct", head + ["retention_pct"], [r for r in pct if r[6] == "all"])
# only a break-down column, total rows blank
alt = [r[:6] + [("" if x=="all" else x) for x in r[6:]] for r in body]
go("total-rows-blank", head, alt)
