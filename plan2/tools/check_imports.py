"""List every import of `analyst_iv` (slice 1) in the src and tests of slice 2, and refuse the rest.

    python check_imports.py SLICE2_DIR SLICE1_SRC_DIR

SLICE2_DIR is analyst-iv-diagnose/ (its src/ and tests/ are scanned); SLICE1_SRC_DIR is
analyst-iv/src/analyst_iv/ on main. Prints one line per import, `file:line module names`, then the
verdict. Exit 0 only when every import is a `from analyst_iv[.module] import name, ...` of a pair in
ALLOWED, and every pair of ALLOWED is defined at the top level of the module on main.

Refused: `import analyst_iv...` (the names used cannot be checked), a star import, a submodule imported
as a name, any pair not in ALLOWED. Out of scope: dynamic imports (importlib, __import__, exec) and relative
imports; the tree has none of either except tests/case_data.py (importlib on slice 2's own case files).
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ALLOWED: dict[str, frozenset[str]] = {
    "analyst_iv": frozenset({"__version__"}),
    "analyst_iv.proposers": frozenset(
        {
            "AnthropicProposer",  # T25, the --model flag
            "DEFAULT_MODEL",  # T25, the default of --model
            "Proposer",
            "ProposerError",
            "ReplayProposer",
            "Request",
            "Response",
            "text_block",
        }
    ),
}


def imports(root: Path) -> list[tuple[str, int, str, tuple[str, ...]]]:
    """(file, line, module, names) for every import of analyst_iv under root/src and root/tests."""
    found = []
    for folder in ("src", "tests"):
        for path in sorted((root / folder).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            name = str(path.relative_to(root))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level == 0:
                    module = node.module or ""
                    if module == "analyst_iv" or module.startswith("analyst_iv."):
                        found.append((name, node.lineno, module, tuple(a.name for a in node.names)))
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name == "analyst_iv" or alias.name.startswith("analyst_iv."):
                            found.append((name, node.lineno, alias.name, ("<import>",)))
    return found


def defined(source: Path) -> set[str]:
    """The names bound at the top level of a module: def, class, assignment, import."""
    names = set()
    for node in ast.parse(source.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, ast.Import | ast.ImportFrom):
            names.update((a.asname or a.name).split(".")[0] for a in node.names)
    return names


def main(slice2: Path, slice1: Path) -> int:
    problems = []
    rows = imports(slice2)
    for file, line, module, names in rows:
        print(f"{file}:{line} {module} {' '.join(names)}")
        for name in names:
            if name == "<import>":
                problems.append(f"{file}:{line}: write `from {module} import name`, not `import`")
            elif name == "*":
                problems.append(f"{file}:{line}: star import from {module}")
            elif name not in ALLOWED.get(module, ()):
                problems.append(f"{file}:{line}: {module}.{name} is not in the allowed list")
    for module, names in sorted(ALLOWED.items()):
        rest = module.removeprefix("analyst_iv").lstrip(".")
        source = slice1 / (rest.replace(".", "/") + ".py" if rest else "__init__.py")
        if not source.is_file():
            problems.append(f"{module}: {source} does not exist on main")
            continue
        problems.extend(
            f"{module}.{name}: not defined in {source}" for name in sorted(names - defined(source))
        )
    print(f"{len(rows)} imports, {len(problems)} problems")
    for problem in problems:
        print(f"  {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
