"""Check the contract stubs: import every module, resolve every annotation, list the public API.

usage: python check_contract.py [SRC_DIR]

Every module is imported with referee, numpy, scipy, yaml and anthropic set to None in
sys.modules, so an import of any of them fails. Exit status 1 if any module fails to import, any
annotation of a public name does not resolve, a public function has no docstring, a dataclass is
not frozen and keyword-only, a stub names a forbidden library, reaches slice 1 beyond the nine
modules it may use, or cites a section number or a task id in a docstring or a comment.
"""

import ast
import dataclasses
import importlib
import inspect
import io
import pkgutil
import re
import sys
import tokenize
import typing
from pathlib import Path

BLOCKED = ("referee", "numpy", "scipy", "yaml", "anthropic")
NINE = {
    "analyst_iv.vocab",
    "analyst_iv.errors",
    "analyst_iv.ledger",
    "analyst_iv.fence",
    "analyst_iv.problems",
    "analyst_iv.proposers",
    "analyst_iv.repair",
    "analyst_iv.readers.text",
    "analyst_iv.readers.docx",
}
FORBIDDEN_WORDS = re.compile(r"\b(?:analytics_lab|referee|numpy|scipy|yaml)\b", re.IGNORECASE)
CITES = re.compile(r"\b(?:contract|design|plan|section)\s+\d|§|\bT\d{2}\b|\b(?:KN|CX|CR|RK)\d+\b")

src = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "src").resolve()
sys.path.insert(0, str(src))
for blocked in BLOCKED:
    sys.modules[blocked] = None  # type: ignore[assignment]

import analyst_iv_diagnose  # noqa: E402

problems: list[str] = []


def texts_of(path: Path) -> list[tuple[int, str]]:
    """The docstrings and comments of a file with their line numbers."""
    source = path.read_text(encoding="utf-8")
    found = [
        (tok.start[0], tok.string)
        for tok in tokenize.generate_tokens(io.StringIO(source).readline)
        if tok.type == tokenize.COMMENT
    ]
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef):
            doc = ast.get_docstring(node, clean=False)
            if doc:
                found.append((node.body[0].lineno, doc))
    return found


def scan_source(path: Path) -> None:
    """Forbidden libraries, slice 1 beyond the nine modules, section and task citations."""
    relative = path.relative_to(src)
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
        for name in names:
            if FORBIDDEN_WORDS.search(name):
                problems.append(f"{relative}:{node.lineno}: imports {name}")
            if name.startswith("analyst_iv.") and not any(
                name == nine or name.startswith(nine + ".") or nine.startswith(name + ".")
                for nine in NINE
            ):
                problems.append(f"{relative}:{node.lineno}: imports {name}, not one of the nine")
    for line, text in texts_of(path):
        if CITES.search(text):
            problems.append(f"{relative}:{line}: cites a section number or a task id")
        if FORBIDDEN_WORDS.search(text):
            problems.append(f"{relative}:{line}: names a forbidden library or package")


modules = ["analyst_iv_diagnose"]
for info in pkgutil.walk_packages(analyst_iv_diagnose.__path__, "analyst_iv_diagnose."):
    modules.append(info.name)
for path in sorted(src.rglob("*.py")):
    scan_source(path)

public = 0
for name in sorted(modules):
    if name == "analyst_iv_diagnose.__main__":
        continue  # runs sys.exit(main()) on import; checked by compile only
    try:
        module = importlib.import_module(name)
    except Exception as error:  # noqa: BLE001
        problems.append(f"{name}: import failed: {type(error).__name__}: {error}")
        continue
    for attr, obj in vars(module).items():
        if attr.startswith("_") or getattr(obj, "__module__", None) != name:
            continue
        if not (inspect.isclass(obj) or inspect.isfunction(obj)):
            continue
        public += 1
        targets = [obj]
        if inspect.isclass(obj):
            methods = inspect.getmembers(obj, inspect.isfunction)
            targets += [m for _, m in methods if m.__module__ == name]
        local = {t.__name__: t for t in getattr(obj, "__type_params__", ())}
        for target in targets:
            try:  # PEP 695 type parameters are not in any namespace until they are passed in
                typing.get_type_hints(target, localns=local)
            except Exception as error:  # noqa: BLE001
                problems.append(
                    f"{name}.{attr}: annotations do not resolve: "
                    f"{type(error).__name__}: {error} ({getattr(target, '__qualname__', target)})"
                )
            if inspect.isfunction(target) and not target.__name__.startswith("_"):
                if not inspect.getdoc(target):
                    problems.append(f"{name}.{target.__qualname__}: no docstring")
        if dataclasses.is_dataclass(obj):
            if not obj.__dataclass_params__.frozen:
                problems.append(f"{name}.{attr}: dataclass is not frozen")
            if not all(field.kw_only for field in dataclasses.fields(obj)):
                problems.append(f"{name}.{attr}: dataclass is not keyword-only")

print(f"{len(modules)} modules imported, {public} public classes and functions checked")
for p in problems:
    print("PROBLEM", p)
sys.exit(1 if problems else 0)
