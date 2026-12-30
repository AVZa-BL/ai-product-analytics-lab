import sys, shutil
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
W = Path(sys.argv[1]); case = W/"case"; name = sys.argv[2]
d = W/"v"/name; d.mkdir(exist_ok=True)
for f in ("header.md","brief.md","changelog.csv","breakdown.csv","retention.csv","players.csv"):
    shutil.copy(case/f, d/f)
if name == "dip":
    lines = []; delta = 0
    for l in (d/"breakdown.csv").read_text().splitlines(keepends=True):
        if l.startswith("2026-11-25,Android,"):
            p = l.rstrip("\n").split(","); old = int(p[-1]); p[-1] = str(old // 2); delta += old - old // 2; l = ",".join(p) + "\n"
        lines.append(l)
    out = []
    for l in lines:
        if l.startswith("2026-11-25,(total),"):
            p = l.rstrip("\n").split(","); p[-1] = str(int(p[-1]) - delta); l = ",".join(p) + "\n"
        out.append(l)
    (d/"breakdown.csv").write_text("".join(out))
if name.startswith("from"):
    start = name[4:]
    lines = [l for l in (d/"breakdown.csv").read_text().splitlines(keepends=True) if l.startswith("period") or l[:10] >= start]
    (d/"breakdown.csv").write_text("".join(lines))
if name == "hole":
    lines = [l for l in (d/"breakdown.csv").read_text().splitlines(keepends=True) if not l.startswith("2026-10-30,")]
    (d/"breakdown.csv").write_text("".join(lines))
paths = {r: d/f for r, f in (("header","header.md"),("brief","brief.md"),("breakdown","breakdown.csv"),("changelog","changelog.csv"))}
r = run_diagnosis(DiagnoseRequest(paths=paths, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS))
md = render_markdown(r.diagnosis)
print(md)
