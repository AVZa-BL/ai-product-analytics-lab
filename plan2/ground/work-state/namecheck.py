"""For each file: every `from analyst_iv_diagnose.X import n` / `from tests.X import n` -> does X exist in the
built tree and define n (top-level def, class, assignment, import)?  Prints file:line, module, name, verdict."""
import ast, sys
from pathlib import Path

BUILT = Path(sys.argv[1])        # built tree root (has src/ and tests/)
files = [Path(a) for a in sys.argv[2:]]

def defined(path: Path) -> set[str]:
    names = set()
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name): names.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names: names.add((a.asname or a.name).split(".")[0])
        elif node.__class__.__name__ == "TypeAlias":
            names.add(node.name.id)
    return names

def locate(mod: str) -> Path | None:
    parts = mod.split(".")
    if parts[0] == "analyst_iv_diagnose":
        base = BUILT / "src" / "analyst_iv_diagnose"
        rest = parts[1:]
    elif parts[0] == "tests":
        base = BUILT / "tests"
        rest = parts[1:]
    else:
        return None
    p = base.joinpath(*rest)
    if p.with_suffix(".py").is_file(): return p.with_suffix(".py")
    if (p / "__init__.py").is_file(): return p / "__init__.py"
    return None

for f in files:
    tree = ast.parse(f.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module and (
            node.module.split(".")[0] in ("analyst_iv_diagnose", "tests")):
            path = locate(node.module)
            for a in node.names:
                if path is None:
                    # maybe `from analyst_iv_diagnose import mod`
                    verdict = "MODULE NOT BUILT"
                else:
                    d = defined(path)
                    if a.name in d: verdict = "ok"
                    else:
                        sub = locate(node.module + "." + a.name)
                        verdict = "ok (submodule)" if sub else "MISSING"
                print(f"{f.name}:{node.lineno} {node.module} {a.name} {verdict}")
