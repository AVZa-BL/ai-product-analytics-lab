import csv, io, json, sys, tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from analyst_iv_diagnose.cli import main
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline-verify")
CASE = V / "case"
def run(ret, hdr=None):
    d = Path(tempfile.mkdtemp(prefix="v-", dir=V)); out = d/"out"
    argv = ["diagnose","--header",str(hdr or CASE/"header.md"),"--brief",str(CASE/"brief.md"),"--breakdown",str(CASE/"breakdown.csv"),
            "--changelog",str(CASE/"changelog.csv"),"--retention",str(ret),"--no-model","--out",str(out)]
    e,o = io.StringIO(), io.StringIO()
    with redirect_stderr(e), redirect_stdout(o): code = main(argv)
    return code, e.getvalue(), o.getvalue(), (out/"diagnosis.md").read_text() if (out/"diagnosis.md").exists() else ""
def sec(md, t):
    ls = md.splitlines()
    if t not in ls: return []
    i = ls.index(t); r=[]
    for l in ls[i+1:]:
        if l.startswith("## "): break
        r.append(l)
    return r
rs = list(csv.reader(open(CASE/"retention6w.csv")))
head, body = rs[0], rs[1:]
print("first cohort", body[0][0], "last", body[-1][0])
for start in ("2026-10-19","2026-11-02","2026-11-09","2026-11-12","2026-11-15","2026-11-16","2026-11-18"):
    kept = [r for r in body if r[0] >= start]
    p = Path(tempfile.mkdtemp(prefix="t-", dir=V))/"retention6w.csv"
    with open(p,"w",newline="") as f: csv.writer(f,lineterminator="\n").writerows([head,*kept])
    code, err, out, md = run(p)
    print("== start", start, "exit", code, err.strip()[-200:])
    for l in sec(md, "## Data checks"):
        if ("parts" in l or "missing or" in l): print("   DC:", l[:230])
    for l in sec(md, "## What moved"):
        if l.startswith("| Daily") or "D1 ret" in l: print("   WM:", l[:200])
