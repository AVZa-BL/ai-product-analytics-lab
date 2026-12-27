"""Regenerate every file block of an OLD section by repoint.py and compare with the NEW section's block."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
REPOINT = P / "tools/repoint.py"
sec = sys.argv[1]
old = (P / f"sections-old/{sec}.md").read_text()
new = (P / f"sections/{sec}.md").read_text()
newblocks = {m.group("path"): (m.group("body") or "") + "\n" for m in BLOCK.finditer(new)}
tmpd = Path(tempfile.mkdtemp(dir=P / "work/rb"))
proj = tmpd / "project"
shutil.copytree(P / "rebase/reference/tree", proj, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
for m in BLOCK.finditer(old):
    rel = m.group("path").split("analyst-iv-diagnose/", 1)[1]
    text = (m.group("body") or "") + "\n"
    f = proj / rel
    f.write_text(text)
    subprocess.run([sys.executable, str(REPOINT), rel], cwd=proj, check=True)
    got = f.read_text()
    cur = newblocks.get(m.group("path"))
    print(("OK   " if got == cur else "DIFF ") + rel)
    if got != cur:
        (tmpd / (rel.replace("/", "_") + ".regen")).write_text(got)
        (tmpd / (rel.replace("/", "_") + ".cur")).write_text(cur or "")
print(tmpd)
