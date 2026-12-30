import sys, importlib.util, shutil, os
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
R = M / "review"
project = mr.Project(SB, str(SB / ".venv/bin/python"), None, [])
w = mr.Worker("wX", R / "termwork/workers/w1", project, R / "termwork/plugin", print)
w.guard(); print("1. guard passes with the right PYTHONPATH")
for label, first in (("sandbox src first", SB / "src"), ("another worker copy first", R / "termwork/workers/w2/src")):
    try:
        w.guard(first); print("2. guard did NOT fail with", label, " <-- BAD")
    except mr.GuardError as e:
        print("2. GuardError with", label, ":", str(e).splitlines()[0][:200])
# the guard when the worker copy has no package at all: the editable install of the SANDBOX would answer
hole = R / "guardhole"; shutil.rmtree(hole, ignore_errors=True)
shutil.copytree(R / "termwork/workers/w1", hole, ignore=shutil.ignore_patterns(".mut_tmp", "__pycache__"))
shutil.rmtree(hole / "src/analyst_iv_diagnose")
w2 = mr.Worker("wH", hole, project, R / "termwork/plugin", print)
try:
    w2.guard(); print("3. guard did NOT fail without the package in the worker copy <-- BAD")
except mr.GuardError as e:
    print("3. GuardError (package missing in the worker copy, sandbox editable install would answer):", str(e).splitlines()[0][:230])
