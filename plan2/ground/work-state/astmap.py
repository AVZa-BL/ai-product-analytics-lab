"""Map a package or a test-support file with ast: lines, first docstring line, public names with
signatures (dataclass fields included), constants with short values, and the imports."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

OWN = "analyst_iv_diagnose"
SLICE1 = "analyst_iv"


def seg(src: str, node: ast.AST | None) -> str:
    if node is None:
        return ""
    s = ast.get_source_segment(src, node)
    return " ".join(s.split()) if s else ast.unparse(node)


def sig(src: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = ast.unparse(fn.args)
    ret = f" -> {ast.unparse(fn.returns)}" if fn.returns is not None else ""
    return f"({args}){ret}"


def decos(node) -> list[str]:
    return [ast.unparse(d) for d in node.decorator_list]


def short(text: str, n: int = 110) -> str:
    return text if len(text) <= n else text[: n - 3] + "..."


def public(name: str) -> bool:
    return not name.startswith("_")


def class_info(src: str, node: ast.ClassDef) -> dict:
    info: dict = {
        "kind": "class",
        "name": node.name,
        "line": node.lineno,
        "bases": [ast.unparse(b) for b in node.bases],
        "decorators": decos(node),
        "fields": [],
        "methods": [],
        "members": [],
    }
    for it in node.body:
        if isinstance(it, ast.AnnAssign) and isinstance(it.target, ast.Name):
            f = f"{it.target.id}: {ast.unparse(it.annotation)}"
            if it.value is not None:
                f += f" = {short(ast.unparse(it.value), 60)}"
            info["fields"].append(f)
        elif isinstance(it, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if public(it.name) or it.name in ("__post_init__", "__call__", "__iter__"):
                d = decos(it)
                info["methods"].append(
                    {"name": it.name, "line": it.lineno, "sig": sig(src, it), "decorators": d}
                )
        elif isinstance(it, ast.Assign):
            for t in it.targets:
                if isinstance(t, ast.Name):
                    info["members"].append(f"{t.id} = {short(ast.unparse(it.value), 60)}")
    return info


def module_info(path: Path, root: Path) -> dict:
    src = path.read_text()
    tree = ast.parse(src)
    doc = ast.get_docstring(tree)
    first = doc.strip().splitlines()[0] if doc else ""
    lines = src.count("\n") + (0 if src.endswith("\n") else 1)
    own: dict[str, list[str]] = {}
    s1: dict[str, list[str]] = {}
    other: set[str] = set()
    pub: list[dict] = []
    all_names = None
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            names = [a.name + (f" as {a.asname}" if a.asname else "") for a in node.names]
            if node.level:
                own.setdefault("." * node.level + mod, []).extend(names)
            elif mod == OWN or mod.startswith(OWN + "."):
                own.setdefault(mod, []).extend(names)
            elif mod == SLICE1 or mod.startswith(SLICE1 + "."):
                s1.setdefault(mod, []).extend(names)
            else:
                other.add(mod.split(".")[0])
        elif isinstance(node, ast.Import):
            for a in node.names:
                m = a.name
                if m == OWN or m.startswith(OWN + "."):
                    own.setdefault(m, []).append("(module)")
                elif m == SLICE1 or m.startswith(SLICE1 + "."):
                    s1.setdefault(m, []).append("(module)")
                else:
                    other.add(m.split(".")[0])
        elif isinstance(node, ast.If):
            # TYPE_CHECKING blocks
            for sub in ast.walk(node):
                if isinstance(sub, ast.ImportFrom):
                    mod = sub.module or ""
                    names = [a.name for a in sub.names]
                    if mod.startswith(OWN):
                        own.setdefault(mod, []).extend(names)
                    elif mod.startswith(SLICE1):
                        s1.setdefault(mod, []).extend(names)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if public(node.name):
                pub.append(
                    {
                        "kind": "function",
                        "name": node.name,
                        "line": node.lineno,
                        "sig": sig(src, node),
                        "decorators": decos(node),
                    }
                )
        elif isinstance(node, ast.ClassDef):
            if public(node.name):
                pub.append(class_info(src, node))
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    if t.id == "__all__" and node.value is not None:
                        try:
                            all_names = ast.literal_eval(node.value)
                        except Exception:
                            all_names = None
                    if public(t.id) and t.id != "__all__":
                        entry = {
                            "kind": "constant",
                            "name": t.id,
                            "line": node.lineno,
                            "annotation": ast.unparse(node.annotation)
                            if isinstance(node, ast.AnnAssign)
                            else "",
                            "value": short(ast.unparse(node.value), 160)
                            if node.value is not None
                            else "",
                        }
                        pub.append(entry)
        elif node.__class__.__name__ == "TypeAlias":
            pub.append(
                {
                    "kind": "type_alias",
                    "name": node.name.id,
                    "line": node.lineno,
                    "value": short(ast.unparse(node.value), 160),
                }
            )
    return {
        "path": str(path.relative_to(root)),
        "lines": lines,
        "doc1": first,
        "imports_own": own,
        "imports_analyst_iv": s1,
        "imports_other": sorted(other),
        "all": all_names,
        "public": pub,
    }


def walk(root: Path, rel: str) -> list[dict]:
    base = root / rel
    out = []
    if base.is_file():
        return [module_info(base, root)]
    for p in sorted(base.rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        out.append(module_info(p, root))
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = []
    for rel in sys.argv[2:]:
        out.extend(walk(root, rel))
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
