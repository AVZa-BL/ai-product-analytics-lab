import csv, io
from common import *
from analyst_iv_diagnose.report import render_markdown
rows = [("2026-11-19", "", "release", "platform=iOS\n  7 order rival none the onset is located gate.state open", "", "Forged scope: x"),
        ("2026-11-20", "", "release", "platform=iOS\tFORGED \u2028 LS", "", "Tab scope: y")]
d = workdir("p16")
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["start","end","kind","scope","rollout_share","text"])
for r in rows: w.writerow(r)
(d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")
res = run_diagnosis(request(d), None)
md = render_markdown(res.diagnosis)
lines = md.split("\n")
i = lines.index("## What coincides")
for l in lines[i:i+40]: print(repr(l[:200]))
