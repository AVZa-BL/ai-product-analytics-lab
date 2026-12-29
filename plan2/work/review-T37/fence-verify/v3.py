import csv, io, sys, time, datetime, contextlib, shutil, tempfile
from pathlib import Path
from analyst_iv_diagnose.cli import main
BASE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/fence/base")
HERE = Path(__file__).parent
# additive breakdown with one dimension of N values, weekly periods like the case
rows = list(csv.reader(open(BASE/"breakdown.csv")))
print(rows[0], len(rows), sorted({r[0] for r in rows[1:]})[:3], "...", sorted({r[0] for r in rows[1:]})[-2:])
def gen(n):
    periods = sorted({r[0] for r in rows[1:]})
    out=[["period","segment","value"]]
    for p in periods:
        tot=0
        for s in range(n):
            out.append([p,f"s{s:05d}","10"])
    buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows(out); return buf.getvalue()
def run(n):
    d=Path(tempfile.mkdtemp(prefix="v3_",dir=str(HERE)))
    shutil.copy(BASE/"header.md",d/"header.md")
    # header for plain additive: strip retention.* lines
    h=[l for l in (BASE/"header.md").read_text().splitlines() if not l.startswith(("retention.","players."))]
    (d/"header.md").write_text("\n".join(h)+"\n")
    (d/"breakdown.csv").write_text(gen(n))
    err=io.StringIO(); t=time.time()
    with contextlib.redirect_stderr(err):
        code=main(["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(d/"o")])
    lines=err.getvalue().splitlines()
    print(f"breakdown nvals={n} exit={code} {time.time()-t:.1f}s last={lines[-1][:100] if lines else ''}; first={lines[0][:150] if lines else ''}", flush=True)
for n in [int(a) for a in sys.argv[1:]]: run(n)
