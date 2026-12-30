import sys, tempfile, subprocess, collections
from pathlib import Path
S = Path(sys.argv[1])
sys.path.insert(0, str(S / "src"))
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.draft import closed_sets, build_request
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
case = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, str(S / "tests/case/make_files.py"), str(case)], check=True, capture_output=True)
roles = {r: case / f for r, f in dict(header="header.md", brief="brief.md", breakdown="breakdown.csv", changelog="changelog.csv", retention="retention.csv", players="players.csv").items()}
req = DiagnoseRequest(paths=roles, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
run = prepare(req, None)
ledger = run.ledger
text = ledger.render()
print("entries", len(ledger), "chars", len(text))
print("files", sorted({e.file for e in ledger}))
fam = collections.Counter(e.location.split("|")[0].split(" ")[0] for e in ledger)
print(fam.most_common(12))
for l in text.split("\n"):
    if "[parsed]" in l: print(l[:200])
print("=====")
for e in ledger:
    if e.location.startswith(("event", "line", "coverage")) and e.file != "header.md":
        print(e.id, e.trust, e.label[:50], "|", e.text[:110], "|", e.file, "|", e.location[:80])
print("=====csv")
import re
print(sorted(set(re.findall(r"[\w.-]+\.(?:csv|md|docx|txt)", text))))
print([l[:160] for l in text.split("\n") if ".csv" in l][:6])
print("=====segment")
print([l[:170] for l in text.split("\n") if "platform=iOS" in l][:3])
print("=====raw")
pl = (case/"players.csv").read_text().splitlines()
print(pl[:3])
pid = pl[1].split(",")[0]
print("player id in ledger:", pid in text)
br = (case/"breakdown.csv").read_text().splitlines()
print(br[:3])
print("retention cells:", [l[:150] for l in text.split("\n") if l.split(" ",2)[2].startswith("[computed] ") and "retention" in l][:2])
import analyst_iv_diagnose.report as rp
