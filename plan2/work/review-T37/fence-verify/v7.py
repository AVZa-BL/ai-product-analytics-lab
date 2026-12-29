import csv, io, sys, time, datetime, contextlib, shutil, tempfile
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
HERE = Path(__file__).parent
def gen(ncols):
    hdr=["cohort_start","cohort_end","age","age_unit","cohort_size","retained"]+[f"dim{i}" for i in range(ncols)]
    out=[hdr]; d0=datetime.date(2026,11,16)
    for k in range(14):
        day=(d0+datetime.timedelta(days=k)).isoformat()
        out.append([day,day,"1","day","200","80"]+["all"]*ncols)
        for c in range(ncols):
            for v in ("a","b"):
                r=[day,day,"1","day","100","40"]+["all"]*ncols; r[6+c]=v; out.append(r)
    buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows(out); return buf.getvalue()
for n in [int(a) for a in sys.argv[1:]]:
    d=Path(tempfile.mkdtemp(prefix="v7_",dir=str(HERE)))
    for f in ("header.md","breakdown.csv","changelog.csv"): shutil.copy(BASE/f,d/f)
    (d/"retention.csv").write_text(gen(n))
    err=io.StringIO(); t=time.time()
    with contextlib.redirect_stderr(err):
        code=main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--changelog",str(d/"changelog.csv"),"--retention",str(d/"retention.csv"),"--no-model","--out",str(d/"o")])
    lines=err.getvalue().splitlines()
    print(f"cols={n} rows={14*(2*n+1)} exit={code} {time.time()-t:.1f}s last={lines[-1][:40] if lines else ''}",flush=True)
