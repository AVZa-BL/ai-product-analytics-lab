"""usage: measure.py OLD|NEW  -> overlay the seven source files and the test of T15 on a copy of the project, run the
test file under sys.monitoring, print executable and run lines of the seven files, and for the lines that T15 adds or
changes against the latest earlier quote."""
import difflib, json, os, re, shutil, subprocess, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
HERE = Path(__file__).resolve().parent
STUBS = HERE.parent / "T14" / "stubs"
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
mode = sys.argv[1]
sdir = "sections-old" if mode == "OLD" else "sections"
def quotes(tid):
    t = (P / sdir / f"{tid}.md").read_text()
    return {m.group("path"): ((m.group("body") or "") + "\n") for m in BLOCK.finditer(t)}
t14 = quotes("T15")
SRC = [p for p in t14 if "/src/" in p]
def previous(path):
    for tid in [f"T{n:02d}" for n in range(14, -1, -1)]:
        q = quotes(tid)
        if path in q:
            return tid, q[path]
    return None, ""
if os.environ.get("STAGE") == "run":
    import sys as _s
    root = Path(os.environ["TREE"])
    files = {str(root / p.removeprefix("analyst-iv-diagnose/")) for p in SRC}
    hit = {f: set() for f in files}
    tool = _s.monitoring.PROFILER_ID
    _s.monitoring.use_tool_id(tool, "m")
    def on_line(code, line):
        f = code.co_filename
        if f in hit:
            hit[f].add(line)
        return _s.monitoring.DISABLE
    _s.monitoring.register_callback(tool, _s.monitoring.events.LINE, on_line)
    _s.monitoring.set_events(tool, _s.monitoring.events.LINE)
    import pytest
    rc = pytest.main(["-q", "-p", "no:cacheprovider", str(root / "tests/test_hypotheses.py"), str(root / "tests/test_gate_actions.py")])
    _s.monitoring.set_events(tool, 0)
    json.dump({f: sorted(v) for f, v in hit.items()}, open(os.environ["OUT"], "w"))
    raise SystemExit(rc)
tree = HERE / f"meas_{mode}"
if tree.exists():
    shutil.rmtree(tree)
src_proj = P / ("sandbox/analyst-iv-diagnose" if mode == "OLD" else "rebase/reference/tree")
shutil.copytree(src_proj, tree / "analyst-iv-diagnose", ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
proj = tree / "analyst-iv-diagnose"
for p, body in t14.items():
    (proj / p.removeprefix("analyst-iv-diagnose/")).write_text(body)
slice1 = P / ("base/analyst-iv/src" if mode == "OLD" else "sandbox2/analyst-iv/src")
env = dict(os.environ, STAGE="run", TREE=str(proj), OUT=str(HERE / f"hit_{mode}.json"), PYTHONPATH=f"{proj/'src'}:{proj}:{slice1}:{STUBS}", PYTHONDONTWRITEBYTECODE="1")
r = subprocess.run([str(P / "baseline2/venv/bin/python"), __file__, mode], cwd=proj, env=env, capture_output=True, text=True)
print(r.stdout[-600:], r.stderr[-600:])
hit = json.load(open(HERE / f"hit_{mode}.json"))
def exec_lines(src):
    code = compile(src, "x", "exec"); out = set()
    def walk(c):
        for _, _, ln in c.co_lines():
            if ln:
                out.add(ln)
        for k in c.co_consts:
            if hasattr(k, "co_lines"):
                walk(k)
    walk(code)
    return out
tot = run = chg = chg_run = 0
for p in SRC:
    ex = exec_lines(t14[p])
    h = set(hit[str(proj / p.removeprefix("analyst-iv-diagnose/"))]) & ex
    tid, prev = previous(p)
    new_lines = t14[p].split("\n"); old_lines = prev.split("\n")
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    changed = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "insert"):
            changed |= set(range(j1 + 1, j2 + 1))
    c = changed & ex
    tot += len(ex); run += len(h); chg += len(c); chg_run += len(c & h)
    print(f"{p.split('/')[-1]:18} prev={tid} executable={len(ex)} run={len(h)} changed_exec={len(c)} changed_run={len(c & h)}")
print(mode, "TOTAL executable", tot, "run", run, "changed executable", chg, "changed run", chg_run)
