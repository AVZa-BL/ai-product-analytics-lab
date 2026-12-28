"""R2-02 skeptic probe: caveat text drift between events.CAVEAT and gates.TABLE_NOT_SHOWN['log_coverage'][0],
run with the two assertions kept vs removed."""
import os, re, subprocess, sys
from pathlib import Path
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests-verify")
COPY = V / "copy5"
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
SRC = COPY / "src" / "analyst_iv_diagnose"
FILES = ["tests/test_events.py", "tests/test_log_pipeline.py", "tests/test_gates.py", "tests/test_gate_states.py", "tests/test_tables.py", "tests/test_report.py", "tests/test_report_sections.py", "tests/test_event_frames.py", "tests/test_quality.py", "tests/test_gate_actions.py"]
MUTANTS = {
  "gates 'might be incomplete'": ("gates.py", "it may be incomplete: a cause that \"\n        \"is not logged", "it might be incomplete: a cause that \"\n        \"is not logged"),
  "events 'might be incomplete'": ("events.py", "it may be incomplete: a cause that \"\n    \"is not logged", "it might be incomplete: a cause that \"\n    \"is not logged"),
  "gates '<D2>'->'<D1>'": ("gates.py", "events from <D1> to <D2>; it may", "events from <D1> to <D1>; it may"),
  "events 'result, not a finding' -> 'result'": ("events.py", "result, not a finding.\"", "result.\""),
  "gates drops 'not a finding'": ("gates.py", "\"result, not a finding.\",\n        \"none: a standing caveat\"", "\"result.\",\n        \"none: a standing caveat\""),
}
def pytest_run(deselect):
    env = dict(os.environ, PYTHONPATH=str(COPY / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    cmd = [PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *FILES]
    for d in deselect: cmd += ["--deselect", d]
    done = subprocess.run(cmd, cwd=COPY, env=env, capture_output=True, text=True, timeout=1500)
    return re.findall(r"^FAILED (\S+)", done.stdout, re.M), done.stdout.strip().splitlines()[-1]

orig_lp = (COPY / "tests/test_log_pipeline.py").read_text()
LINE324 = '    assert TABLE_NOT_SHOWN["log_coverage"][0] == log.CAVEAT\n'
assert orig_lp.count(LINE324) == 1
DESEL = "tests/test_events.py::test_the_coverage_caveat_is_the_text_of_the_standing_blocker"
which = sys.argv[1:] or list(MUTANTS)
for name in which:
    f, old, new = MUTANTS[name]
    p = SRC / f
    orig = p.read_text()
    assert orig.count(old) == 1, (name, orig.count(old))
    try:
        p.write_text(orig.replace(old, new))
        full, last_full = pytest_run([])
        (COPY / "tests/test_log_pipeline.py").write_text(orig_lp.replace(LINE324, ""))
        reduced, last_red = pytest_run([DESEL])
    finally:
        p.write_text(orig)
        (COPY / "tests/test_log_pipeline.py").write_text(orig_lp)
    print(f"== {name}\n  kept   : {last_full}\n    {[x.split('::')[-1][:70] for x in full]}\n  removed: {last_red}\n    {[x.split('::')[-1][:70] for x in reduced]}", flush=True)
