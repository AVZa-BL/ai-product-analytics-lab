import sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set, edited
from analyst_iv_diagnose.cli import main
files = file_set("A")
tmp = Path(tempfile.mkdtemp())
def move(text):
    return text.replace("2026-11-23..2026-11-29", sys.argv[1]).replace("2026-11-16..2026-11-22", sys.argv[2])
f = edited(files, "header", move, tmp)
code = main(["diagnose","--header",str(f["header"]),"--breakdown",str(f["breakdown"]),"--no-model","--out",str(tmp/"out")])
print("exit", code)
print("\n".join((tmp/"out"/"diagnosis.md").read_text().splitlines()[:60]))
import json
d = json.loads((tmp/"out"/"diagnosis.json").read_text())
print(d["status"], [q["path"] for q in d["questions"]], d["mapping"]["windows"])
