import csv, io, sys, time, datetime, contextlib, shutil, tempfile
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
HERE = Path(__file__).parent
def gen(nseg):
    hdr = ["cohort_start","cohort_end","age","age_unit","cohort_size","retained","region"]
    out=[hdr]; d0=datetime.date(2026,11,16)
    for k in range(14):
        day=(d0+datetime.timedelta(days=k)).isoformat()
        out.append([day,day,"1","day",str(nseg*60),str(nseg*21),"all"])
        for s in range(nseg):
            out.append([day,day,"1","day","60","21",f"seg{s:05d}"])
    buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows(out); return buf.getvalue()
def run(nseg):
    d=Path(tempfile.mkdtemp(prefix="v2_",dir=str(HERE)))
    shutil.copy(BASE/"header.md",d/"header.md"); shutil.copy(BASE/"breakdown.csv",d/"breakdown.csv"); shutil.copy(BASE/"changelog.csv",d/"changelog.csv")
    (d/"retention.csv").write_text(gen(nseg))
    err=io.StringIO(); t=time.time()
    with contextlib.redirect_stderr(err):
        code=main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--changelog",str(d/"changelog.csv"),"--retention",str(d/"retention.csv"),"--no-model","--out",str(d/"o")])
    el=time.time()-t
    lines=err.getvalue().splitlines()
    print("\n".join(l[:200] for l in lines[:6]) if "-v" in sys.argv else "", end="") or print(f"nseg={nseg} rows={14*(nseg+1)} exit={code} {el:.1f}s last={lines[-1][:140] if lines else ''}", flush=True)
for n in [int(a) for a in sys.argv[1:] if a.isdigit()]: run(n)
