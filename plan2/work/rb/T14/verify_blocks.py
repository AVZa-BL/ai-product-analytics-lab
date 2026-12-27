"""For every file block of the OLD section: repoint it in a scratch tree seeded from the reference, compare with the NEW block."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PY = str(P / "baseline2/venv/bin/python")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
def blocks(path):
    t = Path(path).read_text()
    return [(m.group("path"), (m.group("body") + "\n") if m.group("body") is not None else "") for m in BLOCK.finditer(t)]
tid = sys.argv[1]
old = blocks(P / f"sections-old/{tid}.md")
new = blocks(P / f"sections/{tid}.md")
tmp = Path(tempfile.mkdtemp(dir=P / f"work/rb/{tid}"))
proj = tmp / "analyst-iv-diagnose"
shutil.copytree(P / "rebase/reference/tree", proj, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
assert [p for p, _ in old] == [p for p, _ in new], ([p for p, _ in old], [p for p, _ in new])
for (path, ob), (_, nb) in zip(old, new):
    rel = path.removeprefix("analyst-iv-diagnose/")
    f = proj / "repoint_scratch" / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    # run repoint inside a tree where the file sits at its real place, to get first-party classification right
    real = proj / rel
    keep = real.read_text() if real.exists() else None
    real.write_text(ob)
    subprocess.run([PY, str(P / "tools/repoint.py"), rel], cwd=proj, check=True)
    got = real.read_text()
    if keep is not None:
        real.write_text(keep)
    print(f"{'EQUAL' if got == nb else 'DIFFERS':8} {rel}")
    if got != nb:
        (tmp / "got.txt").write_text(got); (tmp / "new.txt").write_text(nb)
        print(subprocess.run(["diff", "-u", str(tmp / "got.txt"), str(tmp / "new.txt")], capture_output=True, text=True).stdout)
shutil.rmtree(tmp)
