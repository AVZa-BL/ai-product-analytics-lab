import csv, io, tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from analyst_iv_diagnose.cli import main
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline-verify")
CASE = V/"case"
rs = list(csv.reader(open(CASE/"retention6w.csv"))); head, body = rs[0], rs[1:]
d = Path(tempfile.mkdtemp(prefix="w-", dir=V)); p = d/"retention6w.csv"
with open(p,"w",newline="") as f: csv.writer(f,lineterminator="\n").writerows([head,*[r for r in body if r[0] >= "2026-11-12"]])
out = d/"out"
argv = ["diagnose","--header",str(CASE/"header.md"),"--brief",str(CASE/"brief.md"),"--breakdown",str(CASE/"breakdown.csv"),"--changelog",str(CASE/"changelog.csv"),"--retention",str(p),"--no-model","--out",str(out)]
e,o = io.StringIO(), io.StringIO()
with redirect_stderr(e), redirect_stdout(o): code = main(argv)
md = (out/"diagnosis.md").read_text()
print("exit", code)
ls = md.splitlines()
def sec(t):
    i = ls.index(t); r=[]
    for l in ls[i+1:]:
        if l.startswith("## "): break
        r.append(l)
    return r
for t in ("## Data checks","## Not shown"):
    print(t)
    for l in sec(t):
        if l.strip() and ("failed" in l or "check_failed" in l or "segment_sum" in l or l.startswith("| check")): print("  ", l[:260])
print("## Retention (first lines)")
for l in sec("## Retention")[:8]: print("  ", l[:200])
print("## Installs")
for l in sec("## Installs")[:6]: print("  ", l[:200])
