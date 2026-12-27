"""A line-coverage plugin on sys.monitoring (no coverage package here): COV_DIR, COV_OUT."""
import json
import os
import sys
from pathlib import Path

DIR = os.environ["COV_DIR"]
OUT = os.environ["COV_OUT"]
TOOL = sys.monitoring.COVERAGE_ID
HITS: dict[str, set[int]] = {}


def _line(code, line):
    name = code.co_filename
    if name.startswith(DIR):
        HITS.setdefault(name, set()).add(line)
    return sys.monitoring.DISABLE


sys.monitoring.use_tool_id(TOOL, "cov")
sys.monitoring.register_callback(TOOL, sys.monitoring.events.LINE, _line)
sys.monitoring.set_events(TOOL, sys.monitoring.events.LINE)


def _executable(path: str) -> set[int]:
    code = compile(Path(path).read_text(encoding="utf-8"), path, "exec")
    lines: set[int] = set()
    stack = [code]
    while stack:
        c = stack.pop()
        lines.update(ln for _, _, ln in c.co_lines() if ln is not None)
        stack.extend(k for k in c.co_consts if hasattr(k, "co_lines"))
    return lines


def pytest_sessionfinish(session, exitstatus):
    sys.monitoring.set_events(TOOL, 0)
    result = {}
    for path in sorted(Path(DIR).rglob("*.py")):
        name = str(path)
        executable = _executable(name)
        hit = HITS.get(name, set()) & executable
        result[name] = {
            "executable": len(executable),
            "hit": len(hit),
            "missing": sorted(executable - hit),
        }
    Path(OUT).write_text(json.dumps(result))
