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
 ("S1-a named again", COH, NYO, "if True:", ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-b none named", COH, NYO, "if False:", ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-c provisional let off", COH, NYO, 'if cell_state(blank, self.header, self.header.as_of) not in ("not_yet_observable", "provisional"):', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-d only all row let off", COH, NYO, 'if cell_state(blank, self.header, self.header.as_of) != "not_yet_observable" or row_dim is not None:', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-e as_of minus a day", COH, NYO, 'if cell_state(blank, self.header, self.header.as_of - timedelta(days=1)) != "not_yet_observable":', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-f as_of plus a day", COH, NYO, 'if cell_state(blank, self.header, self.header.as_of + timedelta(days=1)) != "not_yet_observable":', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-g blank unit always day", COH, '            age_unit=self.units.get(age, "day"),\n            cohort_size=self.sizes.get((start, end, dim, seg), 0),  # a row of another age', '            age_unit="day",\n            cohort_size=self.sizes.get((start, end, dim, seg), 0),  # a row of another age', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S1-h any not-due blank in current window closes first_absent to None", COH,
  '    def first_absent(\n        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False\n    ) -> str | None:',
  '    def first_absent(\n        self, windows: Windows, age: int, dim: str, values: list[str], *, older: bool = False\n    ) -> str | None:\n        if any(cell_state(self._blank(s, e, age, None, "all"), self.header, self.header.as_of) == "not_yet_observable" for s, e in self.cohorts(windows.current)):\n            return None', ["tests/test_cohorts.py", "tests/test_retention_pipeline.py"]),
 ("S2-a one char", GAT, "that lasts to the end of the current window", "that last to the end of the current window", ["tests/test_gate_states.py"]),
 ("S2-b reading differs from reason", GAT, "return False, _NO_ONSET, _NO_ONSET", 'return False, _NO_ONSET, "no onset"', ["tests/test_gate_states.py"]),
 ("S2-c reason differs from reading", GAT, "return False, _NO_ONSET, _NO_ONSET", 'return False, "no onset", _NO_ONSET', ["tests/test_gate_states.py"]),
 ("S2-d old words back", GAT, '"no onset was found: no day of the pair is shown to start a move in the headline\'s direction "\n    "that lasts to the end of the current window"', '"no onset was found: the series does not move in the headline\'s direction on any day of "\n    "the pair"', ["tests/test_gate_states.py"]),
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
