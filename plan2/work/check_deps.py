"""Compare the analyst_iv_diagnose modules each built task's source files import with its depends_on in final.json (transitive).
usage: check_deps.py [T18 T19 ...]  (default: every task with a result file). Prints each module imported from a task that is not a dependency."""
import ast, json, sys
from pathlib import Path
P2 = Path(__file__).resolve().parent.parent
f = json.loads((P2 / "final.json").read_text(encoding="utf-8"))
tasks = {t["id"]: t for t in (f["tasks"] if "tasks" in f else f)}
SRC = "analyst-iv-diagnose/src/analyst_iv_diagnose/"
made = {}  # module -> task id
for t in tasks.values():
    for p in t["source_files"]:
        if p.startswith(SRC) and p.endswith(".py"):
            made.setdefault(p[len(SRC):-3].replace("/", "."), t["id"])
def closure(tid, seen=None):
    seen = seen if seen is not None else set()
    for d in tasks[tid]["depends_on"]:
        if d not in seen:
            seen.add(d); closure(d, seen)
    return seen
ids = sys.argv[1:] or [p.name.split(".")[0] for p in sorted((P2 / "status").glob("T*.result.json"))]
bad = 0
for tid in ids:
    deps = closure(tid)
    for p in tasks[tid]["source_files"]:
        path = P2 / "sandbox2" / p
        if not path.exists() or not p.endswith(".py"):
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            mods = []
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("analyst_iv_diagnose"):
                base = node.module.split(".", 1)[1] if "." in node.module else ""
                mods = [base] if base else [a.name for a in node.names]
            elif isinstance(node, ast.Import):
                mods = [a.name.split(".", 1)[1] for a in node.names if a.name.startswith("analyst_iv_diagnose.")]
            for m in mods:
                owner = made.get(m)
                if owner and owner != tid and owner not in deps:
                    bad += 1
                    print(f"{tid} {p.split('/')[-1]}: imports {m} (made by {owner}), not in depends_on {tasks[tid]['depends_on']}")
print("check_deps:", bad, "missing")
