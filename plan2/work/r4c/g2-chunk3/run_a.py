import sys, shutil
from pathlib import Path
from dataclasses import replace
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

W = Path(sys.argv[1]); case = W / "case"; V = W / "v"
def variant(name, breakdown_edit=None, header_extra=""):
    d = V / name; d.mkdir(exist_ok=True)
    for f in ("header.md","brief.md","changelog.csv","breakdown.csv"):
        shutil.copy(case/f, d/f)
    if breakdown_edit:
        t = (d/"breakdown.csv").read_text()
        (d/"breakdown.csv").write_text(breakdown_edit(t))
    if header_extra:
        (d/"header.md").write_text((d/"header.md").read_text() + header_extra)
    return d
def run(d):
    req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    r = run_diagnosis(req)
    return r
def without(*prefixes):
    return lambda t: "".join(l for l in t.splitlines(keepends=True) if not l.startswith(prefixes))
name = sys.argv[2]
if name == "base": d = variant("base")
elif name == "end27": d = variant("end27", without("2026-11-28,","2026-11-29,"))
elif name == "end27dt": d = variant("end27dt", without("2026-11-28,","2026-11-29,"), "data_through: 2026-11-27 23:00\n")
elif name == "start19": d = variant("start19", lambda t: "".join(l for l in t.splitlines(keepends=True) if not l < "2026-11-19"))
r = run(d)
print("status", r.status, r.questions)
md = render_markdown(r.diagnosis)
print(md)
