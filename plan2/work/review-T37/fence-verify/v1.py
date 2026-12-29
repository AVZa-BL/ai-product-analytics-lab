import csv, io, contextlib, shutil, tempfile
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
def run(retention_text=None, breakdown_text=None, changelog_text=None):
    d = Path(tempfile.mkdtemp(prefix="v1_", dir=str(Path(__file__).parent)))
    for n in ("header.md","breakdown.csv","changelog.csv","retention.csv"):
        shutil.copy(BASE/n, d/n)
    if retention_text is not None: (d/"retention.csv").write_text(retention_text)
    if breakdown_text is not None: (d/"breakdown.csv").write_text(breakdown_text)
    if changelog_text is not None: (d/"changelog.csv").write_text(changelog_text)
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),
                     "--changelog",str(d/"changelog.csv"),"--retention",str(d/"retention.csv"),"--no-model","--out",str(d/"o")])
    return code, err.getvalue()
def mod(path, col, value, nrows):
    rows = list(csv.reader(open(path)))
    h = rows[0]; i = h.index(col)
    for r in rows[1:1+nrows]: r[i] = value
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(rows); return buf.getvalue()
# retention: 30 rows with a 100,000-character non-number
big = "7"*100000 + "z"
code, s = run(retention_text=mod(BASE/"retention.csv","retained",big,30))
print("retention: exit", code, "stderr chars", len(s), "lines", len(s.splitlines()), "first-line chars", len(s.splitlines()[0]))
# breakdown: same pattern, value column
big2 = "8"*100000 + "q"
code, s = run(breakdown_text=mod(BASE/"breakdown.csv","value",big2,30))
print("breakdown (pre-existing, slice-2 T-earlier): exit", code, "stderr chars", len(s), "lines", len(s.splitlines()))
# changelog: unknown kind
code, s = run(changelog_text=mod(BASE/"changelog.csv","kind","k"*100000,4))
print("changelog: exit", code, "stderr chars", len(s), "lines", len(s.splitlines()))
