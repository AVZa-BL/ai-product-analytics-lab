"""Real failing runs of the first step of T14 and T15 on the re-based text.
usage: failing_run.py T14|T15"""
import re, shutil, subprocess, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
def quotes(tid):
    t = (P / "sections" / f"{tid}.md").read_text()
    return {m.group("path"): ((m.group("body") or "") + "\n") for m in BLOCK.finditer(t)}
tid = sys.argv[1]
n = int(tid[1:])
tree = P / f"work/rb/{tid}/fail_tree"
if tree.exists():
    shutil.rmtree(tree)
shutil.copytree(P / "rebase/reference/tree", tree / "analyst-iv-diagnose", ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
proj = tree / "analyst-iv-diagnose"
# state before this task: the latest quote of each file in T00..T(n-1)
for k in range(0, n):
    for path, body in quotes(f"T{k:02d}").items():
        rel = path.removeprefix("analyst-iv-diagnose/")
        if (proj / rel).exists() or rel.startswith(("src/", "tests/")):
            (proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (proj / rel).write_text(body)
mine = quotes(tid)
tests = [p for p in mine if p.startswith("analyst-iv-diagnose/tests/")]
for p in tests:
    (proj / p.removeprefix("analyst-iv-diagnose/")).write_text(mine[p])
if tid == "T15":
    (proj / "src/analyst_iv_diagnose/hypotheses.py").unlink(missing_ok=True)
cmd = {"T14": ["tests/test_rank.py"], "T15": ["tests/test_hypotheses.py", "tests/test_gate_actions.py"]}[tid]
import os
env = dict(os.environ, PYTHONPATH=f"{proj/'src'}:{proj}:{P/'sandbox2/analyst-iv/src'}", PYTHONDONTWRITEBYTECODE="1")
r = subprocess.run([str(P / "baseline2/venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider", *cmd], cwd=proj, env=env, capture_output=True, text=True)
print(r.stdout[-2500:], r.stderr[-500:], "exit", r.returncode)
