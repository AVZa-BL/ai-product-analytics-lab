"""G6 (a): drift of the caveat text between events.CAVEAT and the log_coverage blocker of gates.py,
run on a scratch copy with the two copies of the assert kept and then cut."""
import os, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixb-G6")
COPY = HERE / "copy"
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
SRC = COPY / "src" / "analyst_iv_diagnose"
FILES = ["tests/test_events.py", "tests/test_log_pipeline.py", "tests/test_gates.py", "tests/test_gate_states.py",
         "tests/test_tables.py", "tests/test_report.py", "tests/test_report_sections.py", "tests/test_event_frames.py",
         "tests/test_quality.py", "tests/test_gate_actions.py", "tests/test_reasons_step5.py", "tests/test_rules.py",
         "tests/test_end_to_end.py", "tests/test_lifecycle_pipeline.py"]
MUTANTS = {
  "gates 'might be incomplete'": ("gates.py", "it may be incomplete: a cause that \"\n        \"is not logged", "it might be incomplete: a cause that \"\n        \"is not logged"),
  "events 'might be incomplete'": ("events.py", "it may be incomplete: a cause that \"\n    \"is not logged", "it might be incomplete: a cause that \"\n    \"is not logged"),
  "gates '<D2>'->'<D1>'": ("gates.py", "events from <D1> to <D2>; it may", "events from <D1> to <D1>; it may"),
  "events 'result, not a finding' -> 'result'": ("events.py", "result, not a finding.\"", "result.\""),
  "gates drops 'not a finding'": ("gates.py", "\"result, not a finding.\",\n        \"none: a standing caveat\"", "\"result.\",\n        \"none: a standing caveat\""),
}
def pytest_run():
    env = dict(os.environ, PYTHONPATH=str(COPY / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    cmd = [PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *FILES]
    done = subprocess.run(cmd, cwd=COPY, env=env, capture_output=True, text=True, timeout=1700)
    return re.findall(r"^FAILED (\S+)", done.stdout, re.M), done.stdout.strip().splitlines()[-1]

orig_ev = (COPY / "tests/test_events.py").read_text()
orig_lp = (COPY / "tests/test_log_pipeline.py").read_text()
cut_ev = (HERE / "cut_test_events.py").read_text()
cut_lp = (HERE / "cut_test_log_pipeline.py").read_text()
which = sys.argv[1:] or ["(none)"] + list(MUTANTS)
for name in which:
    p = None
    try:
        if name in MUTANTS:
            f, old, new = MUTANTS[name]
            p = SRC / f
            orig = p.read_text()
            assert orig.count(old) == 1, (name, orig.count(old))
            p.write_text(orig.replace(old, new))
        (COPY / "tests/test_events.py").write_text(orig_ev); (COPY / "tests/test_log_pipeline.py").write_text(orig_lp)
        full, last_full = pytest_run()
        (COPY / "tests/test_events.py").write_text(cut_ev); (COPY / "tests/test_log_pipeline.py").write_text(cut_lp)
        reduced, last_red = pytest_run()
    finally:
        if p is not None:
            p.write_text(orig)
        (COPY / "tests/test_events.py").write_text(orig_ev); (COPY / "tests/test_log_pipeline.py").write_text(orig_lp)
    print(f"== {name}\n  kept: {last_full}\n    {[x.split('::')[-1][:80] for x in full]}\n  cut : {last_red}\n    {[x.split('::')[-1][:80] for x in reduced]}", flush=True)
