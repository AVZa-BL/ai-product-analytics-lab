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
file's text (for a file that keeps most of its source, such as figures.py). `New here: every
other definition.` stands for all the definitions of SLICE2_FILE that no other list names, and
none may be defined in the heavy file (so a definition that was changed and is not under
`Adapted here` is refused). `New here: none.` says that every definition of SLICE2_FILE is named by
another list, and refuses one that is not.

A file that keeps fewer than 90 percent of the heavy file's definitions (a definition is kept when
SLICE2_FILE defines it by the same name or its `Adapted here` list gives it as the original of a
`(was X)` name) must have a `Left out here` line that accounts for every other definition of the
heavy file: by name, and by one item `N other definitions` (with what they are in brackets) for
the rest, where N is the number of definitions that no name of the header accounts for. The
item is checked in any file that has one.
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


EVERY_OTHER = "every other definition"
NONE = "none"
OTHER_COUNT = re.compile(r"(\d+) other definitions")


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
    new = [name for name, _ in names(head, "New here")]
    if kept == [EVERY_OTHER] and new == [EVERY_OTHER]:
        problems.append(f"`{EVERY_OTHER}` stands for both the kept and the new definitions")
    elif kept == [EVERY_OTHER]:
        named = {n for key in LISTS[1:] for _, n in names(head, key)}
        named |= {n for key in LISTS[1:] for n, _ in names(head, key)}
        kept = [name for name in mine if name not in named]
    elif new in ([EVERY_OTHER], [NONE]):
        named = {n for key in LISTS[:3] for _, n in names(head, key)}
        named |= {n for key in LISTS[:3] for n, _ in names(head, key)}
        others = [name for name in mine if name not in named]
        if new == [NONE]:
            problems.extend(f"new: {name} is defined here and no list names it" for name in others)
            others = []
        new = others
    for name in kept:
        if name not in heavy or name not in mine or heavy[name] != mine[name]:
            problems.append(f"kept: {name} is missing or differs")
    adapted = names(head, "Adapted here")
    for name, was in adapted:
        if name not in mine or was not in heavy:
            problems.append(
                f"adapted: {name} is not defined here, or {was} is not in the heavy file"
            )
    left = [name for name, _ in names(head, "Left out here")]
    counts = [name for name in left if OTHER_COUNT.fullmatch(name)]
    left = [name for name in left if name not in counts]
    for name in left:
        if name not in heavy or name in mine:
            problems.append(f"left out: {name} is not in the heavy file, or is defined here")
    for name in new:
        if name not in mine or name in heavy:
            problems.append(f"new: {name} is not defined here, or the heavy file has it")
    originals = {was for _, was in adapted}
    gone = [name for name in heavy if name not in mine and name not in originals]
    share = 1 - len(gone) / len(heavy) if heavy else 1.0
    unaccounted = len([name for name in gone if name not in left])
    stated = [int(OTHER_COUNT.fullmatch(name).group(1)) for name in counts]
    if len(stated) > 1:
        problems.append("left out: more than one `N other definitions` item")
    elif stated and stated[0] != unaccounted:
        problems.append(
            f"left out: the header says {stated[0]} other definitions, "
            f"the heavy file has {unaccounted} that no name of the header accounts for"
        )
    elif not stated and share < 0.9 and unaccounted:
        what = "no `Left out here` line" if not left else f"{unaccounted} not accounted for"
        problems.append(
            f"left out: {share:.0%} of the heavy file's definitions are kept and {what}"
        )
    print(f"{mine_path}: {len(problems)} problems")
    for problem in problems:
        print(f"  {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
