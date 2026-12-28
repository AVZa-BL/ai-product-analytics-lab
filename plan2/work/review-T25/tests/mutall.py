"""Run the writers' hand-made changes of one task in a private copy, keeping EVERY failing test.
usage: mutall.py <task> <workerdir> <testfiles comma> <out.json> <i/n>"""
import json, re, subprocess, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
task, worker, tests, out, part = sys.argv[1:6]
i, n = map(int, part.split("/"))
W = P / "work" / task
sys.path.insert(0, str(W))
import importlib
ml = importlib.import_module("mutations_list")
MUT = Path(worker) / "analyst-iv-diagnose"
PY = P / "sandbox2" / "analyst-iv-diagnose" / ".venv" / "bin" / "python"
results = []
for number, (what, edits) in enumerate(ml.MUTATIONS, 1):
    if (number - 1) % n != i:
        continue
    originals = {}
    try:
        for path, old, new in edits:
            cur = (MUT / path).read_text()
            originals.setdefault(path, cur)
            if cur.count(old) != 1:
                raise SystemExit(f"mutation {number}: {old!r} found {cur.count(old)} times in {path}")
            (MUT / path).write_text(cur.replace(old, new))
        env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{MUT}/src:{MUT}", "PYTHONDONTWRITEBYTECODE": "1",
               "PYTEST_ADDOPTS": "-p no:cacheprovider"}
        res = subprocess.run([str(PY), "-m", "pytest", *tests.split(","), "-q", "--tb=no", "-rfE"],
                             cwd=MUT, env=env, capture_output=True, text=True, timeout=1500).stdout
    finally:
        for path, text in originals.items():
            (MUT / path).write_text(text)
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", res, re.M)
    results.append({"n": number, "change": what, "failed": failed})
    print(number, len(failed), what[:70], flush=True)
    Path(out).write_text(json.dumps(results, indent=1))
