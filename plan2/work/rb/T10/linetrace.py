"""pytest plugin: which lines of diagnose.py and cli.py run (a line tracer; no branch information)."""
import sys, threading
from pathlib import Path

TARGETS = {}
for name in ("diagnose", "cli"):
    path = Path("src/analyst_iv_diagnose") / f"{name}.py"
    TARGETS[str(path.resolve())] = (name, path)
HIT = {k: set() for k in TARGETS}


def _tracer(frame, event, arg):
    fn = frame.f_code.co_filename
    if fn in HIT:
        def local(frame, event, arg):
            if event == "line":
                HIT[fn].add(frame.f_lineno)
            return local
        HIT[fn].add(frame.f_lineno)
        return local
    return None


def _lines(code):
    out = set()
    for _, _, line in code.co_lines():
        if line:
            out.add(line)
    for const in code.co_consts:
        if hasattr(const, "co_lines"):
            out |= _lines(const)
    return out


sys.settrace(_tracer)


def pytest_sessionfinish(session):
    sys.settrace(None)
    for fn, (name, path) in TARGETS.items():
        code = compile(path.read_text(), fn, "exec")
        executable = _lines(code)
        missed = sorted(executable - HIT[fn])
        print(f"\nTRACE {name}: {len(executable) - len(missed)} of {len(executable)} lines run; missed {missed}")
