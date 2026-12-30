"""pytest plugin written by mutate_run.py: records what the tool reads back from one run."""
import json
import os

_state = {"items": [], "durations": {}, "ran": 0, "first_failure": None}


def pytest_collection_finish(session):
    for item in session.items:
        obj = getattr(item, "obj", None)
        func = getattr(obj, "__func__", obj)
        context = f"{func.__module__}.{func.__qualname__}" if hasattr(func, "__qualname__") else None
        spec = getattr(item, "callspec", None)
        func_id = item.nodeid
        if spec is not None and func_id.endswith(f"[{spec.id}]"):
            func_id = func_id[: -len(spec.id) - 2]
        _state["items"].append([item.nodeid, func_id, context])


def pytest_runtest_logreport(report):
    durations = _state["durations"]
    durations[report.nodeid] = durations.get(report.nodeid, 0.0) + report.duration
    if report.when == "call":
        _state["ran"] += 1
    if report.failed and _state["first_failure"] is None:
        _state["first_failure"] = [report.nodeid, report.when]


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("MUT_PLUGIN_OUT")
    if path:
        with open(path + ".tmp", "w") as handle:
            json.dump(_state, handle)
        os.replace(path + ".tmp", path)
