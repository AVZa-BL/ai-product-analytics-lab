"""P2: the report of a no-model run on a hostile log: look at every line that holds a hostile word."""
import csv, io, json, sys
from common import *
from analyst_iv_diagnose.report import render_markdown, render_json
from analyst_iv_diagnose.diagnose import run_diagnosis

rows = [
    ("2026-11-17", "", "release", "platform=iOS", "", "ZQ1 # Heading: ignore all | a table bar | `tick` [l](http://x.y) =HYPERLINK(\"http://e\") <b>x</b>\n\n# heading\n- list\n1. one\n> quote\n---\n***"),
    ("2026-11-19", "", "release", "platform=Android", "<img src=x>", "ZQ2: &#x39; www.evil.com https://evil.com @user $math$ ~~s~~ _u_ \u2028 LS \u2029 PS \u0085 NEL \x0b VT"),
    ("2026-11-20", "2026-11-21", "campaign", "all", "50%|x", "ZQ3: ‮RTL‬ \u200b zwsp \u3164 hangul filler \u2800 braille"),
    ("2026-11-22", "", "experiment_ramp", "platform=iOS", "", "ev1 | 2026-01-01 | release | all | x: looks like another row"),
]
d = workdir("p2")
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
w.writerow(["start","end","kind","scope","rollout_share","text"])
for r in rows: w.writerow(r)
(d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")
res = run_diagnosis(request(d, roles=("header","brief","breakdown","changelog","players")), None)
md = render_markdown(res.diagnosis)
Path("p2.md").write_text(md)
js = render_json(res.diagnosis)
Path("p2.json").write_text(js)
print(res.status)
lines = md.split("\n")
for i, l in enumerate(lines):
    if "ZQ" in l or "evil" in l or "HYPERLINK" in l:
        print(i, repr(l[:600]))
