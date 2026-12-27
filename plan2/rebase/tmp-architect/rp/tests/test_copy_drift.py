"""A file copied from slice 1 names the definitions it kept, so that a fix made to slice 1 later
cannot pass the copy by.

The first thirty lines of a copy under src/ are its header:

    # copy: analyst-iv/src/analyst_iv/readers/csv.py
    # same: _check_header=3f40d291 _refusal=0c1b99e2     (byte for byte slice 1's)
    # adapted: _filled_rows=d5134dd8                     (changed here, on purpose)

Each name carries the first eight hex digits of the sha256 of slice 1's source of that definition
when the copy was made: a function or a class from its first decorator or `def` line to its last
line, a constant from its assignment. The test fails when slice 1's source of a name is no longer
that, whether the copy kept the definition or adapted it: the change is read, ported where it
applies, and the hash updated. It fails too when a definition listed as the same is no longer
slice 1's. Slice 1 is read as text and never imported: most of its modules need a package that
this project does not install.

A module of tests/ that is not a test (`conftest.py`, a shared helper) and that slice 1's tests/
has too must be slice 1's byte for byte: a copy of a whole file has no header to watch.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parents[1]
ROOT = HERE.parents[2]  # the repository: analyst-iv/ and analyst-iv-diagnose/ side by side
HEADER = re.compile(r"^# (copy|same|adapted): *(\S.*)$")
MEANT_AS_HEADER = re.compile(r"^#\s*(copy|same|adapted)\s*:", re.IGNORECASE)  # a slip is caught


@functools.cache
def definitions(path: Path) -> dict[str, str]:
    """The source of each function, class and constant at the top of a file, by name: the lines
    from its first decorator to its last."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    found: dict[str, str] = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            names = [node.name]
        elif isinstance(node, ast.Assign):
            names = [target.id for target in node.targets if isinstance(target, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names = [node.target.id]
        else:
            continue
        first = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", []))])
        found.update(dict.fromkeys(names, "".join(lines[first - 1 : node.end_lineno])))
    return found


def digest(source: str | None) -> str | None:
    return None if source is None else hashlib.sha256(source.encode()).hexdigest()[:8]


def header_of(path: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """The header lines of a file as (key, value) pairs, and the lines among its first thirty that
    mean to be a header line and are not read as one (a misspelt key would let a copy drift)."""
    asked = [
        line
        for line in path.read_text(encoding="utf-8").splitlines()[:30]
        if MEANT_AS_HEADER.match(line)
    ]
    read = [found.groups() for line in asked if (found := HEADER.match(line))]
    return read, [line for line in asked if not HEADER.match(line)]


def test_nothing_that_slice_1_changed_or_a_copy_edited_goes_unseen() -> None:
    problems: list[str] = []
    copies: list[str] = []
    for path in sorted((PROJECT / "src").rglob("*.py")):
        where = path.relative_to(PROJECT).as_posix()
        lines, unread = header_of(path)
        if not (lines or unread):
            continue
        copies.append(where)
        problems += [f"{where}: a header line is not read: {line!r}" for line in unread]
        origins = [value for key, value in lines if key == "copy"]
        if len(origins) != 1:
            problems.append(f"{where}: needs exactly one `# copy:` line, has {len(origins)}")
            continue
        theirs = definitions(ROOT / origins[0])
        for key, value in lines:
            for item in value.split() if key != "copy" else ():
                name, _, recorded = item.partition("=")
                now = digest(theirs.get(name))
                if now != recorded:
                    problems.append(
                        f"{where}: slice 1's `{name}` changed ({recorded} when copied, "
                        f"{now or 'gone'} now in {origins[0]}): port the change or update the hash"
                    )
                elif key == "same" and digest(definitions(path).get(name)) != recorded:
                    problems.append(
                        f"{where}: {name} is listed as the same as slice 1's and is not: "
                        "restore it, or list it under adapted"
                    )

    assert not problems, "\n".join(problems)
    # The scan does not pass on nothing: the two copies this project has made so far are found.
    assert {"src/analyst_iv_diagnose/inputs.py", "src/analyst_iv_diagnose/readers/table.py"} <= set(
        copies
    )


def test_a_support_module_of_the_tests_that_slice_1_has_too_is_slice_1s_byte_for_byte() -> None:
    theirs = ROOT / "analyst-iv" / "tests"
    shared = [
        path
        for path in HERE.parent.glob("*.py")
        if not path.name.startswith("test_") and (theirs / path.name).is_file()
    ]

    assert "conftest.py" in [path.name for path in shared]
    assert [p.name for p in shared if p.read_bytes() != (theirs / p.name).read_bytes()] == []
