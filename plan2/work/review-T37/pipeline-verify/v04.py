import io, tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from analyst_iv_diagnose.cli import main
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline-verify")
CASE = V/"case"
def run(as_of, ages, ret="retention.csv"):
    d = Path(tempfile.mkdtemp(prefix="q-", dir=V)); out = d/"out"
    t = (CASE/"header.md").read_text().replace("as_of: 2026-12-01", f"as_of: {as_of}").replace("retention.ages: 1", f"retention.ages: {ages}")
    t = t.replace("metric: Daily active players","metric: D1 retention of installs",1) + "headline: retention\n"
    (d/"header.md").write_text(t)
    argv = ["diagnose","--header",str(d/"header.md"),"--retention",str(CASE/ret),"--changelog",str(CASE/"changelog.csv"),"--no-model","--out",str(out)]
    e,o = io.StringIO(), io.StringIO()
    with redirect_stderr(e), redirect_stdout(o): code = main(argv)
    md = (out/"diagnosis.md").read_text() if (out/"diagnosis.md").exists() else ""
    ls = md.splitlines()
    qs = []
    if "## Questions" in ls:
        i = ls.index("## Questions")
        for l in ls[i+1:]:
            if l.startswith("## "): break
            if l.strip(): qs.append(l)
    return code, e.getvalue().strip().replace(str(V),"<V>")[-120:], qs, [l for l in md.splitlines() if l.startswith("| D") and "retention" in l][:3]
for as_of, ages in [("2026-12-01","7, 1"),("2026-11-30","7, 1"),("2026-11-29","7, 1"),("2026-11-26","7, 1"),("2026-11-22","7, 1"),("2026-11-24","1")]:
    print(as_of, ages, "->", run(as_of, ages))
