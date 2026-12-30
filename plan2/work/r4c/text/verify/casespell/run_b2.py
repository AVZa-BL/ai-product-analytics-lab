import sys, shutil
from pathlib import Path
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose import quality

W = Path(sys.argv[1]); case = W / "case"; V = W / "v"
name = sys.argv[2]; nocheck = len(sys.argv) > 3 and sys.argv[3] == "nocheck"
d = V / name; d.mkdir(exist_ok=True)
for f in ("header.md","brief.md","changelog.csv","breakdown.csv","retention.csv","players.csv"):
    shutil.copy(case/f, d/f)
def edit(f, fn):
    (d/f).write_text(fn((d/f).read_text()))
if name.startswith("lc_ret"):
    edit("retention.csv", lambda t: t.replace(",iOS,", ",ios,").replace(",iOS\n", ",ios\n"))
if name == "lc_ret_col":
    edit("retention.csv", lambda t: t.replace("platform", "Platform", 1))
if name.startswith("lc_log"):
    edit("changelog.csv", lambda t: t.replace("platform=iOS", "platform=ios"))
if name == "nocohort_due":
    edit("retention.csv", lambda t: "".join(l for l in t.splitlines(keepends=True) if not l.startswith("2026-11-27,")))
if name == "nocohort_notdue":
    edit("retention.csv", lambda t: "".join(l for l in t.splitlines(keepends=True) if not l.startswith("2026-11-29,")))
    edit("header.md", lambda t: t.replace("as_of: 2026-12-01", "as_of: 2026-11-30"))
if name == "players_hole":
    edit("players.csv", lambda t: "".join(l for l in t.splitlines(keepends=True) if not l.split(",")[1:2] == ["2026-11-25"]))
if name == "ret_total_all":
    edit("retention.csv", lambda t: t.replace(",all\n", ",All\n"))
if name == "total_case":
    edit("breakdown.csv", lambda t: t.replace("(total),(total)", "(Total),(Total)"))
if nocheck:
    quality._other_letters = lambda data, table: []
paths = {r: d/f for r, f in (("header","header.md"),("brief","brief.md"),("breakdown","breakdown.csv"),("changelog","changelog.csv"),("retention","retention.csv"),("players","players.csv"))}
if name == "base_noret":
    paths.pop("retention"); paths.pop("players")
req = DiagnoseRequest(paths=paths, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
r = run_diagnosis(req)
print("status", r.status, r.questions)
print(render_markdown(r.diagnosis))
