import csv, io
from common import *
from analyst_iv_diagnose.report import render_markdown
d = workdir("p17")
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["start","end","kind","scope","rollout_share","text"])
w.writerow(["2026-11-19", "", "release", "platform=iOS | x", "", "Bar scope: y"])
(d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")
res = run_diagnosis(request(d), None)
md = render_markdown(res.diagnosis)
for l in md.split("\n"):
    if l.startswith("| ev1") or l.startswith("ev1 "): print(repr(l[:260]))
print(res.diagnosis.events[0].name if hasattr(res.diagnosis, "events") else "")
