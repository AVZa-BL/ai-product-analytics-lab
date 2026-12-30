import csv, io, sys
sys.path.insert(0, "src"); sys.path.insert(0, ".")
from tests.test_retention_pipeline import *

def drop(pred):
    def edit(text):
        rows = list(csv.reader(io.StringIO(text)))
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows([rows[0], *(r for r in rows[1:] if not pred(r))])
        return out.getvalue()
    return edit

def run(label, as_of="2026-12-01", pred=None, header=None):
    files = edited(file_set("B"), "header", lambda t: (header or (lambda x: x))(t.replace("2026-12-01", as_of)), scratch())
    if pred:
        files = edited(files, "retention", drop(pred), scratch())
    d = run_diagnosis(ask(files)).diagnosis
    c = next(c for c in d.computed.checks if c.name == "parts_sum_to_total")
    print(f"{label:70s} {c.state:7s} {c.reason}")

run("11-29 not due, absent (as_of 11-30)", "2026-11-30", lambda r: r[0] == "2026-11-29")
run("11-28 due + 11-29 not due, both absent", "2026-11-30", lambda r: r[0] in ("2026-11-28", "2026-11-29"))
run("11-29 not due absent + 11-25 iOS D1 absent (due)", "2026-11-30", lambda r: r[0] == "2026-11-29" or (r[0] == "2026-11-25" and r[2] == "1" and r[6] == "iOS"))
run("11-29 not due: Android row only absent", "2026-11-30", lambda r: r[0] == "2026-11-29" and r[6] == "Android")
run("11-29 not due: all row only absent", "2026-11-30", lambda r: r[0] == "2026-11-29" and r[6] == "all")
run("11-29 due (as_of 12-01), absent", "2026-12-01", lambda r: r[0] == "2026-11-29")
run("lag 2, as_of 12-01: 11-28 absent (provisional cell)", "2026-12-01", lambda r: r[0] == "2026-11-28", lambda t: t.replace("lag_days: 0", "lag_days: 2"))
# ages 1 and 7: the D7 rows of the cohorts of 11-24..11-29 are not due on 12-01
ages = lambda t: t.replace("retention.ages: 1", "retention.ages: 1,7")
run("ages 1 7: D7 rows of 11-24..11-29 absent (not due on 12-01)", "2026-12-01", lambda r: r[2] == "7" and "2026-11-24" <= r[0] <= "2026-11-29", ages)
run("ages 1 7: D7 row of 11-23 absent (due on 12-01)", "2026-12-01", lambda r: r[2] == "7" and r[0] == "2026-11-23", ages)
run("ages 1 7: D7 rows 11-24..29 AND 11-23 absent", "2026-12-01", lambda r: r[2] == "7" and "2026-11-23" <= r[0] <= "2026-11-29", ages)
