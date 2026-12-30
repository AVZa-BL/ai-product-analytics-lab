"""Reviewer r2: drive run_job with fake pytest results and check the status each exit code gets."""
import sys, importlib.util, types
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
R = M / "review/r2"
project = mr.Project(R / "toyS", sys.executable, None, [])
w = mr.Worker("w1", R / "toyS_work/workers/w1", project, R / "toyS_work/plugin", print)
w.sync(); w.src_digest0 = w.src_digest()
text = (R / "toyS/src/tp/spin.py").read_text()
muts, _ = mr.generate("tp/spin.py", text); m = muts[0]
class Sel:  # two functions; function 1 fails alone
    funcs = ["tests/test_spin.py::test_spin", "tests/test_spin.py::test_other"]
    fails_alone = set()
    def full_seconds(self, keep): return 1.0
sel = Sel()
args = types.SimpleNamespace(timeout_factor=5.0, timeout_min=20.0)
ctx = types.SimpleNamespace(args=args, selector=sel, texts={"tp/spin.py": text})
def run_with(script):
    calls = iter(script)
    def fake(args_, timeout, **kw):
        c = next(calls); return mr.Run(*c)
    w.pytest = fake
    row = mr.run_job(ctx, w, m, [0], "line")
    assert (w.src / "tp/spin.py").read_bytes() == text.encode(), "file not restored"
    return row
Run = lambda code, timed=False, sec=1.0, out="", data=None: (code, timed, sec, out, data or {})
cases = {
 "exit 0, ran 1": [Run(0, data={"ran": 1})],
 "exit 0, ran 0": [Run(0, data={"ran": 0})],
 "exit 1, failure recorded": [Run(1, data={"first_failure": ["t::x", "call"], "ran": 1})],
 "exit 1, no failure recorded": [Run(1, data={"ran": 1})],
 "exit 2 (no ERROR collecting)": [Run(2, out="boom")],
 "exit 3": [Run(3, out="INTERNALERROR")],
 "exit 4": [Run(4, out="usage")],
 "exit 5 (no tests)": [Run(5, out="no tests ran")],
 "timeout, control ok, limit fits": [Run(None, True, 20.0), Run(0, False, 1.0)],
 "timeout, control fails": [Run(None, True, 20.0), Run(1, False, 1.0)],
 "timeout, control timeout": [Run(None, True, 20.0), Run(None, True, 80.0)],
 "exit 1 AND timed_out flag": [Run(1, True, 20.0, data={"first_failure": ["t::x", "call"]}), Run(0, False, 1.0)],
}
for label, script in cases.items():
    row = run_with(script)
    print(f"{label:<34} -> {row['status']:<9} killed_by={row.get('killed_by')}  {row.get('first_line','')[:70]}")
# the files selected: function 1 fails alone and is the only one selected -> unjudged error
sel.fails_alone = {0}
row = mr.run_job(ctx, w, m, [0], "line"); print("only selected test fails alone ->", row["status"], row.get("unjudged"))
