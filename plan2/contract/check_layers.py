"""Check the import graph of the stubs against the task list.

usage: python check_layers.py [FINAL_JSON]

Exit status 1 if the modules import each other in a cycle; if a stub module is created by no task,
or by two; or if a module imports one that its creating task cannot yet have, with no later task
that modifies the importer after the imported module exists (creation order). Prints the layers
(0 is a module that imports nothing of the package) and the imports that rely on a modifying task.
"""

import ast
import json
import sys
from pathlib import Path

PKG = "analyst_iv_diagnose"
PREFIX = f"analyst-iv-diagnose/src/{PKG}/"
here = Path(__file__).resolve().parent
src = here / "src" / PKG
final = Path(sys.argv[1] if len(sys.argv) > 1 else here.parent / "final.json")

stubs = {
    p.relative_to(src).with_suffix("").as_posix().replace("/", "."): p for p in src.rglob("*.py")
}
problems: list[str] = []


def imports_of(path: Path) -> set[str]:
    """The modules of the package that a file imports."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
        else:
            continue
        for name in names:
            rel = name.removeprefix(PKG).removeprefix(".")
            if not name.startswith(PKG):
                continue
            for candidate in (rel or "__init__", f"{rel}.__init__"):
                if candidate in stubs:
                    found.add(candidate)
                    break
    return found - {module_of(path)}


def module_of(path: Path) -> str:
    return path.relative_to(src).with_suffix("").as_posix().replace("/", ".")


graph = {name: imports_of(path) for name, path in stubs.items()}

# Layers, and a cycle if there is one.
layer: dict[str, int] = {}
visiting: list[str] = []


def depth(name: str) -> int:
    if name in layer:
        return layer[name]
    if name in visiting:
        cycle = [*visiting[visiting.index(name) :], name]
        problems.append("import cycle: " + " -> ".join(cycle))
        return 0
    visiting.append(name)
    layer[name] = 1 + max((depth(d) for d in graph[name]), default=-1)
    visiting.pop()
    return layer[name]


for name in sorted(graph):
    depth(name)

# Who creates and who modifies each stub, and who comes before whom.
tasks = {t["id"]: t for t in json.loads(final.read_text(encoding="utf-8"))["tasks"]}
creator: dict[str, list[str]] = {}
modifiers: dict[str, list[str]] = {}
for tid, task in tasks.items():
    made = {*task["source_files"], *(c["dest"] for c in task["copies"])}
    for path in made | set(task["modifies_existing"]):
        if path.startswith(PREFIX) and path.endswith(".py"):
            rel = path.removeprefix(PREFIX).removesuffix(".py").replace("/", ".")
            (creator if path in made else modifiers).setdefault(rel, []).append(tid)

ancestors: dict[str, set[str]] = {}


def before(tid: str) -> set[str]:
    if tid not in ancestors:
        ancestors[tid] = set()
        for dep in tasks[tid]["depends_on"]:
            ancestors[tid] |= {dep} | before(dep)
    return ancestors[tid]


for name in sorted(stubs):
    if len(creator.get(name, [])) != 1:
        problems.append(f"{name}: created by {creator.get(name, [])}, not by exactly one task")
for name in sorted(set(creator) - set(stubs)):
    problems.append(f"{name}: a task creates it and there is no stub module")

late: list[str] = []
for name, deps in sorted(graph.items()):
    if len(creator.get(name, [])) != 1:
        continue
    maker = creator[name][0]
    for dep in sorted(deps):
        if len(creator.get(dep, [])) != 1:
            continue
        owner = creator[dep][0]
        if owner == maker or owner in before(maker):
            continue
        adders = [m for m in modifiers.get(name, []) if owner == m or owner in before(m)]
        if adders:
            late.append(f"{name} imports {dep} (made by {owner}) in {', '.join(adders)}")
        else:
            problems.append(
                f"{name} (made by {maker}) imports {dep} (made by {owner}); no later task adds it"
            )

edges = sum(len(d) for d in graph.values())
print(f"{len(stubs)} modules, {edges} imports among them, {max(layer.values()) + 1} layers")
for number in range(max(layer.values()) + 1):
    print(f"layer {number}: " + ", ".join(sorted(n for n, v in layer.items() if v == number)))
print(f"{len(late)} imports are added by a modifying task after the imported module exists:")
for line in late:
    print("  " + line)
for p in problems:
    print("PROBLEM", p)
sys.exit(1 if problems else 0)
