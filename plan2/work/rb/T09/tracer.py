"""Which executable lines of the three modules the rows of the tests run (a line tracer: it does not see which way a branch went)."""
import sys, trace, os
from pathlib import Path
tree = Path("tree").resolve()
os.chdir(tree)
sys.path[:0] = [str(tree / "src"), str(tree)]
import pytest

def measure(label, files, args):
    tr = trace.Trace(count=True, trace=False, ignoredirs=[sys.prefix, sys.exec_prefix, "/usr/lib"])
    code = tr.runfunc(pytest.main, ["-q", "-p", "no:cacheprovider", *args])
    counts = tr.results().counts
    for f in files:
        path = str((tree / f).resolve())
        executable = set(trace._find_executable_linenos(path)) - {0}
        run = {ln for (fn, ln), c in counts.items() if fn == path and ln in executable}
        missed = sorted(executable - run)
        print(f"{label}: {f}: {len(run)} of {len(executable)} executable lines run; missed {missed} (pytest exit {code})", flush=True)

which = sys.argv[1]
if which == "report":
    measure("test_report.py", ["src/analyst_iv_diagnose/report.py"], ["tests/test_report.py"])
else:
    measure("test_fence+test_repair", ["src/analyst_iv_diagnose/fence.py", "src/analyst_iv_diagnose/repair.py"],
            ["tests/test_fence.py", "tests/test_repair.py"])
