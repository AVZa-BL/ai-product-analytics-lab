import sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set, edited
from analyst_iv_diagnose.cli import main
files = file_set("A")
tmp = Path(tempfile.mkdtemp())
for flag, val in (("--current", "2026-11-23..\x1b[2K\x07x"), ("--base", "a\u2028b\tc")):
    code = main(["diagnose","--header",str(files["header"]),"--breakdown",str(files["breakdown"]),"--no-model",flag,val,"--out",str(tmp/"out")])
    print("exit", code)
# header key with ESC
def edit(text):
    return text.replace("metric:", "met\x1b[2Kric:", 1)
f = edited(files, "header", edit, tmp)
code = main(["diagnose","--header",str(f["header"]),"--breakdown",str(f["breakdown"]),"--no-model","--out",str(tmp/"out2")])
print("exit", code)
