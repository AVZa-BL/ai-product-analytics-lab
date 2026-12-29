import sys, time, subprocess, os
from pathlib import Path
sys.path.insert(0,'.')
from t08_gen import build
C, V, days, nages = (int(x) for x in sys.argv[1:5]); tag = f"c{C}v{V}d{days}a{nages}"
ages = tuple(range(1, nages+1))
fs = build(C, V, tag, ages=ages, days=days)
h = Path(fs["header"]).read_text().replace("retention.ages: 1", "retention.ages: " + ", ".join(map(str, ages)))
hp = Path("hostile")/tag/"header.md"; hp.write_text(h)
cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(hp), "--brief", str(fs["brief"]), "--breakdown", str(fs["breakdown"]), "--changelog", str(fs["changelog"]), "--retention", str(fs["retention"]), "--no-model", "--out", f"hostile/{tag}/out", "--force"]
t = time.time()
r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400)
dt = time.time() - t
sz = os.path.getsize(f"hostile/{tag}/retention.csv")
import resource; rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024
print(f"rss={rss:.0f}MB C={C} V={V} days={days} ages={nages} rc={r.returncode} {dt:.1f}s file={sz:,}B :: {(r.stderr or r.stdout).strip().splitlines()[-1][:160]}", flush=True)
