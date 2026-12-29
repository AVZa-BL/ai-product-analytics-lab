import csv, tempfile
from pathlib import Path
from dataclasses import replace
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline-verify")
CASE = V/"case"
rs = list(csv.reader(open(CASE/"retention6w.csv"))); head, body = rs[0], rs[1:]
def mk(kept):
    p = Path(tempfile.mkdtemp(prefix="t-", dir=V))/"retention6w.csv"
    with open(p,"w",newline="") as f: csv.writer(f,lineterminator="\n").writerows([head,*kept])
    return p
for label, kept in [("start 11-12 (before window 11-09..11-15 partly absent)", [r for r in body if r[0] >= "2026-11-12"]),
                    ("full table minus ONE all row on 2026-11-10 (D1)", [r for r in body if not (r[0]=="2026-11-10" and r[6]=="all")]),
                    ("full table minus ONE all row on 2026-11-18 (base window)", [r for r in body if not (r[0]=="2026-11-18" and r[6]=="all")])]:
    f = dict(header=CASE/"header.md", brief=CASE/"brief.md", breakdown=CASE/"breakdown.csv", changelog=CASE/"changelog.csv", retention=mk(kept))
    r = prepare(DiagnoseRequest(paths=f, current=None, base=None, no_model=True, max_repairs=2))
    print("==", label)
    for c in r.computed.checks if hasattr(r.computed,"checks") else []:
        pass
    chk = [c for c in r.checks if c.name in ("parts_sum_to_total","rows_complete")] if hasattr(r,"checks") else None
    print("  checks:", [(c.name, c.state, c.reason) for c in (chk or [])])
    bad = [(c.win, c.age, c.dim, c.seg) for c in r.computed.retention if c.segment_sum is False]
    print("  cells with segment_sum False:", bad[:6], len(bad))
