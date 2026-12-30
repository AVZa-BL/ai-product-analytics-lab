import sys, shutil
from pathlib import Path
sys.argv = ["x", str(Path(sys.argv[1])), "end27"]
exec(open(str(Path(sys.argv[1])/"run_a.py")).read().split("name = sys.argv[2]")[0])
for nm, d in (("end27", variant("end27", without("2026-11-28,","2026-11-29,"))), ("end27dt", variant("end27dt", without("2026-11-28,","2026-11-29,"), "data_through: 2026-11-27 23:00\n"))):
    r = run(d)
    print(nm, "actions:", r.diagnosis.gates.actions)
