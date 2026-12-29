import cProfile, pstats, io, sys, contextlib, shutil, tempfile
from pathlib import Path
sys.argv=[sys.argv[0]]+sys.argv[1:]
import v2
from analyst_iv_diagnose.cli import main
n=int(sys.argv[1])
d=Path(tempfile.mkdtemp(prefix="v4_",dir=str(v2.HERE)))
for f in ("header.md","breakdown.csv","changelog.csv"): shutil.copy(v2.BASE/f,d/f)
(d/"retention.csv").write_text(v2.gen(n))
pr=cProfile.Profile()
err=io.StringIO()
with contextlib.redirect_stderr(err):
    pr.runcall(main,["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--changelog",str(d/"changelog.csv"),"--retention",str(d/"retention.csv"),"--no-model","--out",str(d/"o")])
s=io.StringIO(); ps=pstats.Stats(pr,stream=s).strip_dirs().sort_stats("cumulative"); ps.print_stats(22); print(s.getvalue()[:5500])
