import sys
sys.path.insert(0,'.')
from lib import *
from pathlib import Path
from tests.case_data import file_set
fs = dict(file_set("B"))
lines = Path(fs["retention"]).read_text().splitlines()
head = lines[0].split(",")   # cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform
i = head.index("platform")
out = [",".join(head + ["country"])]
seen_all = set()
for l in lines[1:]:
    c = l.split(",")
    p = c[i]
    if p == "all":
        out.append(",".join(c + ["all"]))
    else:
        out.append(",".join(c + ["all"]))
        c2 = list(c); c2[i] = "all"
        out.append(",".join(c2 + [{"iOS":"US","Android":"ROW"}[p]]))
d = Path(__file__).parent/"variants"/"two"; d.mkdir(parents=True, exist_ok=True)
(d/"retention.csv").write_text("\n".join(out)+"\n")
fs["retention"] = d/"retention.csv"
try:
    fx = fx_from_files(fs)
    print("two columns: ok;", len({e.location.split('dim=')[1].split('|')[0] for e in fx.ledger if 'dim=' in e.location and 'D1 retention' in e.location}), "dims")
except Exception as e:
    print("two columns:", type(e).__name__, str(e)[:400])
