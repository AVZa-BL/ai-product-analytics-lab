import csv, io, sys, contextlib, shutil, tempfile, re
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
HERE = Path(__file__).parent
rows=list(csv.reader(open(BASE/"breakdown.csv")))
def rename(old,new):
    h=[new if c==old else c for c in rows[0]]
    buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows([h]+rows[1:]); return buf.getvalue()
for new in ["platform","(crossed)","(total)","Value","PERIOD"]:
    d=Path(tempfile.mkdtemp(prefix="v6_",dir=str(HERE)))
    shutil.copy(BASE/"header.md",d/"header.md")
    h=[l for l in (BASE/"header.md").read_text().splitlines() if not l.startswith(("retention.","players."))]
    (d/"header.md").write_text("\n".join(h)+"\n")
    (d/"breakdown.csv").write_text(rename("platform",new))
    err=io.StringIO()
    with contextlib.redirect_stderr(err):
        code=main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(d/"o")])
    lines=err.getvalue().splitlines()
    print("=====",repr(new),"exit",code,lines[0][:230] if lines else "")
    p=d/"o"/"diagnosis.md"
    if p.exists():
        for l in p.read_text().splitlines():
            if re.search(r"crossed cells|no segments|reversal:", l) and len(l)<300: print("   ",l[:200])
