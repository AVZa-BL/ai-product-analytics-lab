"""R2-03: the events table and the gate line with ' | ' in the text or the scope."""
import csv, io
from common import *
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.diagnose import run_diagnosis

def write_log(d, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    for r in rows: w.writerow(r)
    (d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")

for label, scope, text in [("pipe in text", "platform=iOS", "Build 12: login fix | cache purge"),
                           ("pipe in scope", "platform=iOS | wk2", "Build 12: login fix")]:
    d = workdir("v4")
    write_log(d, [("2026-11-19","","release",scope,"",text)])
    res = run_diagnosis(request(d), None)
    md = render_markdown(res.diagnosis)
    print(f"[{label}]")
    for l in md.split("\n"):
        if "Build 12" in l or "cache purge" in l:
            print("   ", l[:260])
    ev = res.diagnosis.computed.events[0]
    print("    reader: name=%r scope=%r" % (ev.name, ev.scope.text()))
