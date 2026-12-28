"""A pytest plugin: records which lines of src/analyst_iv_diagnose run (sys.monitoring, 3.12).
Usage: pytest -p linecov ; env LINECOV_OUT=file.json, LINECOV_ROOT=path (appends/merges)."""
import json, os, sys
ROOT = os.environ["LINECOV_ROOT"]
OUT = os.environ["LINECOV_OUT"]
mon = sys.monitoring
TOOL = 3
seen: dict[str, set[int]] = {}

def on_line(code, line):
    fn = code.co_filename
    if fn.startswith(ROOT):
        seen.setdefault(fn, set()).add(line)
    return mon.DISABLE

def pytest_configure(config):
    mon.use_tool_id(TOOL, "linecov")
    mon.register_callback(TOOL, mon.events.LINE, on_line)
    mon.set_events(TOOL, mon.events.LINE)

def pytest_sessionfinish(session, exitstatus):
    mon.set_events(TOOL, 0)
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT))
    for fn, lines in seen.items():
        data.setdefault(fn, [])
        data[fn] = sorted(set(data[fn]) | lines)
    json.dump(data, open(OUT, "w"))
