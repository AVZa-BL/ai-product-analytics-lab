```python
"""Write the files and apply the patches of the plan, in the folder you run it from.

usage, from the root of a fresh copy of the repository:  python3 extract_plan.py PLAN.md [T05]

Without a task id it handles every task section in order, so a path that several tasks quote ends as its
last block; with one (T05) only that section. A file block replaces the file whole; a patch block is
applied with `git apply`, and every patch is checked before the first file is written. It stops at the
first block that cannot be applied, says which one, and prints what it did.
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

MARKER = re.compile(r"^<!-- (file|patch): (\S+) -->\s*$")
FENCE = re.compile(r"^(`{3,})([^`]*)$")
TASK = re.compile(r"^## (?:Manual task|Task) (T\d\d)\b")


def blocks(lines):
    """(task, kind, path, text, line) of every file and patch block, in document order."""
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
        marked = MARKER.match(lines[i - 1]) if i else None
        if task and marked:
            text = "".join(f"{row}\n" for row in lines[i + 1 : end])
            yield task, marked.group(1), marked.group(2), text, i + 1
        i = end + 1


def apply_diff(diff, where, check=False):
    command = ["git", "apply", "--whitespace=nowarn"] + (["--check"] if check else []) + ["-"]
    done = subprocess.run(command, input=diff.encode(), capture_output=True)
    if done.returncode:
        sys.exit(f"extract_plan: {where}: git apply failed: {done.stderr.decode().strip()[:300]}"
                 " (run it from the root of a fresh copy of the repository)")


def main(argv):
    if not 1 <= len(argv) <= 2:
        sys.exit(__doc__)
    only = argv[1] if len(argv) == 2 else None
    if not Path(".git").exists():
        sys.exit("extract_plan: run it from the root of a fresh copy of the repository (there is no .git here)")
    if not Path(argv[0]).is_file():
        sys.exit(f"extract_plan: the plan {argv[0]} is not a file")
    lines = Path(argv[0]).read_text(encoding="utf-8").split("\n")
    chosen = [b for b in blocks(lines) if not only or b[0] == only]
    for task, kind, path, text, line in chosen:
        if path.startswith("/") or ".." in Path(path).parts:
            sys.exit(f"extract_plan: {task}, line {line}, {kind} {path}: the path is not relative to the repository root")
    written = {path for _, kind, path, _, _ in chosen if kind == "file"}
    for task, kind, path, text, line in chosen:  # no file is written until every patch is known to apply
        if kind == "patch" and path not in written:
            apply_diff(text, f"{task}, line {line}, patch {path}", check=True)
    made, paths = Counter(), set()
    for task, kind, path, text, line in chosen:
        where = f"{task}, line {line}, {kind} {path}"
        if kind == "patch":
            apply_diff(text, where)
        else:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_bytes(text.encode("utf-8"))
        paths.add(path)
        made[task, kind] += 1
    if not made:
        sys.exit(f"extract_plan: no block found{' for ' + only if only else ''}")
    for task in sorted({t for t, _ in made}):
        print(f"{task}: " + ", ".join(f"{made[task, kind]} {kind}" for kind in ("file", "patch") if made[task, kind]))
    total = Counter()
    for (_, kind), count in made.items():
        total[kind] += count
    print(f"extract_plan: file blocks {total['file']}, patches {total['patch']}; "
          f"{len(paths)} paths written or patched (a later block of a path replaces an earlier one)")


if __name__ == "__main__":
    main(sys.argv[1:])
```
