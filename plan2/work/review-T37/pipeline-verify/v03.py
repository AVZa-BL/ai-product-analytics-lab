import csv, io, random, sys, tempfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from analyst_iv_diagnose.cli import main
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline-verify")
CASE = V/"case"
random.seed(11)
def table(nseg, ages, days=42, start=date(2026,10,19), col="country"):
    out = [["cohort_start","cohort_end","age","age_unit","cohort_size","retained",col]]
    for d in range(days):
        c = start + timedelta(days=d)
        for a in ages:
            tn = tr = 0
            for s in range(nseg):
                n = random.randint(20,60); r = max(0,min(n,int(n*(0.5/(a**0.3))+random.randint(-3,3))))
                out.append([c.isoformat(),c.isoformat(),str(a),"day",str(n),str(r),f"C{s:03d}"]); tn+=n; tr+=r
            out.append([c.isoformat(),c.isoformat(),str(a),"day",str(tn),str(tr),"all"])
    return out
def hdr(ages):
    d = Path(tempfile.mkdtemp(prefix="h-", dir=V))
    t = (CASE/"header.md").read_text().replace("retention.ages: 1","retention.ages: "+", ".join(map(str,ages)))
    (d/"header.md").write_text(t); return d/"header.md"
for nseg, ages in [(10,[1]),(25,[1]),(35,[1]),(40,[1]),(20,[1,2,3])]:
    d = Path(tempfile.mkdtemp(prefix="r-", dir=V)); rp = d/"retention.csv"
    with open(rp,"w",newline="") as f: csv.writer(f,lineterminator="\n").writerows(table(nseg,ages))
    out = d/"out"
    argv = ["diagnose","--header",str(hdr(ages)),"--brief",str(CASE/"brief.md"),"--breakdown",str(CASE/"breakdown.csv"),"--changelog",str(CASE/"changelog.csv"),"--retention",str(rp),"--no-model","--out",str(out)]
    e,o = io.StringIO(), io.StringIO()
    with redirect_stderr(e), redirect_stdout(o): code = main(argv)
    md = (out/"diagnosis.md").read_text() if (out/"diagnosis.md").exists() else ""
    q = [l for l in md.splitlines() if "characters" in l][:2]
    print(nseg, ages, "exit", code, e.getvalue().strip()[-150:].replace(str(V),"<V>"), q)
