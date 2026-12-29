import csv, io, sys, contextlib, shutil, tempfile, re
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
HERE = Path(__file__).parent
def run(name, retention_text):
    d=Path(tempfile.mkdtemp(prefix="v5_",dir=str(HERE)))
    for f in ("header.md","breakdown.csv","changelog.csv"): shutil.copy(BASE/f,d/f)
    (d/"retention.csv").write_text(retention_text)
    err=io.StringIO()
    with contextlib.redirect_stderr(err):
        code=main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--changelog",str(d/"changelog.csv"),"--retention",str(d/"retention.csv"),"--no-model","--out",str(d/"o")])
    lines=err.getvalue().splitlines()
    md=(d/"o"/"diagnosis.md").read_text() if (d/"o"/"diagnosis.md").exists() else ""
    return code, lines, md
rows=list(csv.reader(open(BASE/"retention.csv")))
def rename(newname):
    out=[rows[0][:6]+[newname]]+[r for r in rows[1:]]
    buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows(out); return buf.getvalue()
for name in ["platform","(crossed)","(total)"]:
    code,lines,md=run(name,rename(name))
    print("=====",repr(name),"exit",code,lines[-1][:60] if lines else "")
    for i,l in enumerate(md.splitlines()):
        if re.search(r"crossed|no segments|\(total\)|split", l) and len(l)<300:
            print("   ",l[:200])
