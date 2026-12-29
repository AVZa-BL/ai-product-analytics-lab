#!/usr/bin/env python3
"""Write the files, make the copies and apply the patches of the plan, in the folder you run it from.

usage, from the root of a fresh copy of the repository:  python3 extract_plan.py PLAN.md [T05]

Without a task id it handles every task section in order; with one (T05, or a manual task) only that
section. A file block replaces the file whole, so a later block of the same path wins; a copy block
copies its source file and applies its diff; a patch block is applied with `git apply`. It stops at
the first block that cannot be applied, says which one, and prints what it did.
"""
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

MARKER = re.compile(r"^<!-- (file|patch): (\S+) -->\s*$")
COPY = re.compile(r"^<!-- copy: (\S+) from (\S+) -->\s*$")
FENCE = re.compile(r"^(`{3,})([^`]*)$")
TASK = re.compile(r"^## (?:Manual task|Task) (T\d\d)\b")


def blocks(lines):
    """(task, kind, path, source, text, line) of every file, copy and patch block, in document order."""
    task, i = None, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):  # a heading that is not a task section ends the task
            found = TASK.match(line)
            task = found.group(1) if found else None
        fence = FENCE.match(line)
        if not fence:
            i += 1
            continue
        end = i + 1
        while end < len(lines):  # a closing fence is only backticks and at least as long as the opening one
            closing = lines[end].strip()
            if closing and set(closing) == {"`"} and len(closing) >= len(fence.group(1)) and lines[end][0] == "`":
                break
            end += 1
        else:
            sys.exit(f"extract_plan: the fence opened at line {i + 1} is never closed")
        previous = lines[i - 1] if i else ""
        marked, copied = MARKER.match(previous), COPY.match(previous)
        if task and (marked or copied):
            text = "".join(f"{row}\n" for row in lines[i + 1 : end])
            if marked:
                yield task, marked.group(1), marked.group(2), None, text, i + 1
            else:
                yield task, "copy", copied.group(1), copied.group(2), text, i + 1
        i = end + 1


def apply_diff(diff, where):
    done = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=diff.encode(), capture_output=True)
    if done.returncode:
        sys.exit(f"extract_plan: {where}: git apply failed: {done.stderr.decode().strip()[:300]}"
                 " (run it from the root of a fresh copy of the repository)")


def main(argv):
    if not 1 <= len(argv) <= 2:
        sys.exit(__doc__)
    only = argv[1] if len(argv) == 2 else None
    lines = Path(argv[0]).read_text(encoding="utf-8").split("\n")
    made, paths = Counter(), set()
    for task, kind, path, source, text, line in blocks(lines):
        if only and task != only:
            continue
        where = f"{task}, line {line}, {kind} {path}"
        if path.startswith("/") or ".." in Path(path).parts:
            sys.exit(f"extract_plan: {where}: the path is not relative to the repository root")
        if kind == "patch":
            apply_diff(text, where)
        else:
            if kind == "copy":
                if not Path(source).is_file():
                    sys.exit(f"extract_plan: {where}: the source {source} does not exist here")
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, path)
                if text:
                    apply_diff(text, where)
            else:
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                Path(path).write_bytes(text.encode("utf-8"))
            paths.add(path)
        made[task, kind] += 1
    if not made:
        sys.exit(f"extract_plan: no block found{' for ' + only if only else ''}")
    for task in sorted({t for t, _ in made}):
        what = ", ".join(f"{made[task, kind]} {kind}" for kind in ("file", "copy", "patch") if made[task, kind])
        print(f"{task}: {what}")
    total = Counter()
    for (_, kind), count in made.items():
        total[kind] += count
    print(f"extract_plan: file blocks {total['file']}, copies {total['copy']}, patches {total['patch']}; "
          f"{len(paths)} paths written (a later block of a path replaces an earlier one)")


if __name__ == "__main__":
    main(sys.argv[1:])
