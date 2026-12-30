import subprocess, sys, shutil, os
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
MT = ROOT / "work/r4cs-verify/mt"
SB = ROOT / "sandbox2/analyst-iv-diagnose"
PY = SB / ".venv/bin/python"
COH = "src/analyst_iv_diagnose/cohorts.py"
GAT = "src/analyst_iv_diagnose/gates.py"
NYO = 'if cell_state(blank, self.header, self.header.as_of) != "not_yet_observable":'
M = [
 ("X1-i unread flag removed", COH, "                    unread = True  # a cohort not yet due, or the window before of the older pair\n", "                    pass\n", ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("X1-j first_absent scans current only", COH, "        For the older pair (`older`) the window before is not read.\"\"\"\n        for window in (windows.base, windows.current):", "        For the older pair (`older`) the window before is not read.\"\"\"\n        for window in (windows.current,):", ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("X1-k blank given retained=0 (looks present)", COH, "            retained=None,\n            dim=dim,\n            seg=seg,\n            line=0,\n        )\n\n    def first_absent", "            retained=0,\n            dim=dim,\n            seg=seg,\n            line=0,\n        )\n\n    def first_absent", ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("X2-e none branch never taken", GAT, 'if onset.text == "none":', 'if onset.text == "nonex":', ["tests/test_gate_states.py"]),
 ("X2-g words truncated", GAT, "\n    \"that lasts to the end of the current window\"\n", "\n    \"\"\n", ["tests/test_gate_states.py"]),
]
only = sys.argv[1:] 
for name, rel, old, new, tests in M:
    if only and not any(name.startswith(o) for o in only): continue
    src = (SB / rel).read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p = MT / rel
    p.write_text(src.replace(old, new))
    try:
        env = dict(os.environ, PYTHONPATH=str(MT / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
        r = subprocess.run([str(PY), "-m", "pytest", "-q", "--no-header", "-rf", *tests], cwd=MT, env=env, capture_output=True, text=True)
        lines = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
        print(f"== {name}: exit {r.returncode}")
        for l in lines[:12]: print("   ", l[:230])
    finally:
        p.write_text(src)
