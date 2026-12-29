"""Check the origin header of a file that slice 2 derived from a file of the heavy slice 1 tree.

    python check_headers.py HEAVY_FILE SLICE2_FILE

The header is the run of `#` lines at the top of SLICE2_FILE (see RULES.md, section c). Refused:
no header; a name under `Kept as written there` that is not a top-level definition of both files
with the same text; a name under `Adapted here` that is not defined in SLICE2_FILE or whose
original (the name, or the one after `(was X)`) is not defined in the heavy file; a name under
`Left out here` that is not defined in the heavy file or is defined in SLICE2_FILE; a name under
`New here` that is not defined in SLICE2_FILE or that the heavy file defines too. `Kept whole.`
means the two files hold the same text after the header. `Kept as written there: every other
definition.` stands for all the definitions that no other list names, and each must be the heavy
file's text (for a file that keeps most of its source, such as figures.py).
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

LISTS = ("Kept as written there", "Adapted here", "Left out here", "New here")


def definitions(source: str) -> dict[str, str]:
    lines = source.splitlines()
    found = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            first = min([d.lineno for d in node.decorator_list] + [node.lineno])
            found[node.name] = "\n".join(lines[first - 1 : node.end_lineno])
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if isinstance(target, ast.Name):
                found[target.id] = "\n".join(lines[node.lineno - 1 : node.end_lineno])
    return found


def header(source: str) -> str:
    lines = []
    for line in source.splitlines():
        if not line.startswith("#"):
            break
        lines.append(line[1:].strip())
    return " ".join(lines)


def names(text: str, key: str) -> list[tuple[str, str]]:
    """The (name, original name) pairs of one list; the original is `(was X)` or the name."""
    stop = "|".join((*LISTS, "Kept whole"))
    found = re.search(rf"{key}: (.*?)(?=(?:{stop})|$)", text)
    if not found:
        return []
    pairs = []
    for item in re.split(r",\s*(?![^()]*\))", found.group(1)):
        item = item.strip(" ,.")
        if item:
            name = re.sub(r"\s*\(.*?\)", "", item).strip(" ,.")
            was = re.search(r"\(was (\w+)\)", item)
            pairs.append((name, was.group(1) if was else name))
    return pairs


def main(heavy_path: Path, mine_path: Path) -> int:
    heavy_text, mine_text = heavy_path.read_text(), mine_path.read_text()
    head = header(mine_text)
    problems = []
    if not head.startswith("Origin:"):
        problems.append("no `# Origin:` header")
    heavy, mine = definitions(heavy_text), definitions(mine_text)
    if "Kept whole" in head:
        body = "\n".join(line for line in mine_text.splitlines() if not line.startswith("#"))
        original = "\n".join(line for line in heavy_text.splitlines() if not line.startswith("#"))
        if body.strip() != original.strip():
            problems.append("`Kept whole` but the text differs from the heavy file")
    kept = [name for name, _ in names(head, "Kept as written there")]
    if kept == ["every other definition"]:
        named = {n for key in LISTS[1:] for _, n in names(head, key)}
        named |= {n for key in LISTS[1:] for n, _ in names(head, key)}
        kept = [name for name in mine if name not in named]
    for name in kept:
        if name not in heavy or name not in mine or heavy[name] != mine[name]:
            problems.append(f"kept: {name} is missing or differs")
    for name, was in names(head, "Adapted here"):
        if name not in mine or was not in heavy:
            problems.append(
                f"adapted: {name} is not defined here, or {was} is not in the heavy file"
            )
    for name, _ in names(head, "Left out here"):
        if name not in heavy or name in mine:
            problems.append(f"left out: {name} is not in the heavy file, or is defined here")
    for name, _ in names(head, "New here"):
        if name not in mine or name in heavy:
            problems.append(f"new: {name} is not defined here, or the heavy file has it")
    print(f"{mine_path}: {len(problems)} problems")
    for problem in problems:
        print(f"  {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
