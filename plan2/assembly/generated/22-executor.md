## For the executor

Work task by task in the order of the [index](#index-of-the-tasks): T00 to T37 are commits and T38 is manual. One task, one commit: each ends with its tests green, `ruff check` clean and its files committed.

- **Where commands run.** From `analyst-iv-diagnose/` with the venv active, unless a step says the repository root. The 2 patches, which change files outside `analyst-iv-diagnose/` (`.github/workflows/ci.yml` in T00 and `README.md` in T37), are applied from the repository root with `git apply`, and every Step 6 goes to the repository root inside a subshell, `( cd ... && git add ... && git commit ... )`, so that the next command is still typed from `analyst-iv-diagnose/`. File markers and `git add` paths are relative to the repository root.
- **Markers.** A fenced block under `<!-- file: PATH -->` is the whole content of the file at PATH; under `<!-- patch: PATH -->` it is a diff for `git apply`, run from the repository root. A bash block that begins with `# expect: fail` must exit non-zero: it is the red run before the code. A text block that begins with `$ ` is that command with its real output, which ends with `(exit code N)` when the exit code is not zero; any other text block quotes output or data and is not run. Paths and durations in quoted output are normalised (`0.XXs`). A closing fence is as long as its opening fence (a README that holds fences is quoted in a longer one), and where one path is quoted twice the last block wins (45 paths are quoted more than once).
- **The steps.** Every built task section has the same 6 steps. Step 1 writes the failing tests; Step 2 runs them and watches them fail; Step 3 writes the code; Step 4 runs the task's own tests and lint (quoted), then the whole suite and the linter, `python -m pytest -q && ruff check src tests` (typed, not quoted: its output changes with every task); Step 5 is evidence, a record of how the tests were checked and not an action (a text block in it that begins with `$ ` is a command all the same and is typed: where a task has such blocks, they are the evidence of a deletion); Step 6 commits. T00 has no red run, because the install needs the project files, and its steps run in another order (Step 2 creates the environment and Step 3 writes the tests; its section says so); T37 has shell checks in place of tests. T38 has steps of its own, which a person types.
- **Getting the files out.** The script below, run from the repository root as `python3 ../extract_plan.py analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-replayable-plan.md [T05]` (see the example below), writes every file block of the plan (or of one task) and applies the patches with `git apply`; typing the blocks by hand gives the same files. Without a task id it writes the final version of every file at once (a path quoted by several tasks ends as its last block): use that form to compare with the finished tree, and to work task by task call it with one id at a time, in order. It writes the tests and the code of a task together, so after it the `# expect: fail` block of a task's red run (its Step 2) passes, the code being there already: skip that run, or write the test blocks by hand to see it. T00 has no red run: after the script, type its Step 2 (the environment, which the script does not create), then its Step 4 and its Step 6. The script runs no command, so a file that a task deletes is still there after it (`analyst-iv-diagnose/docs/design/case/sim.py`, `analyst-iv-diagnose/docs/design/case/make_files.py`, `analyst-iv-diagnose/docs/design/case/gen_retention.py` and `analyst-iv-diagnose/docs/design/case/case_numbers.py` in T01 and `analyst-iv-diagnose/tests/case/case_numbers.py` in T36); the command of that task removes it when you type the task's commands. It checks every patch before it writes a file, stops at the first block that cannot be applied and says which; when it ends it says how many file blocks and patches it made and how many paths it wrote or patched. Save it outside the repository and call it by its path: kept inside, it would show in `git status`.

Example, from the root of a fresh copy of the repository that holds this plan, the script saved in the folder above it, for the first task (the file blocks and the patch of T00 are written; nothing else is touched):

```bash
python3 ../extract_plan.py analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-replayable-plan.md T00
```

It prints the tasks it handled and a last line that says what it did:

```text
T00: 7 file, 1 patch
extract_plan: file blocks 7, patches 1; 8 paths written or patched (a later block of a path replaces an earlier one)
```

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

- **When a command prints something other than the plan shows.** Expected differences: a path, a duration or a temporary name (quoted outputs are normalised, so these show only in yours), the version of a dependency (the install takes the newest within the ranges of `pyproject.toml`), the lines of a quoted traceback that name the interpreter's own import machinery (a quote leaves them out, or gives them with the usual system path, such as `/usr/lib/python3.12/importlib/__init__.py`, as its task says; the lines that name a file of the project, and the error itself, must match), and a count of test cases in a task whose limits say that it was recorded with later files present. Any other difference (another exit status, a test that fails where the plan shows it passing, a patch that does not apply) is a finding: stop there, do not edit the quoted file or the plan to make it match, and report the task, the step and the command.
- **Commits.** `git commit` needs a name and an e-mail address: if `git config user.name` prints nothing, set both for the repository (`git config user.name "Your Name"`, `git config user.email you@example.com`). A hook that rejects a commit is a finding to report, not something to bypass.
- **Branch and delivery.** Work on a branch made from the commit that holds this plan: for example `git switch -c feat/analyst-iv-diagnose`. The 38 commits hold 116,500 quoted lines of files (code, tests, data and documents). Review them commit by commit, or cut the work at the cut line (T25) and review the first part alone: it is a complete tool, a verified diagnosis for additive and ratio metrics with next checks.
- **Commit messages.** The blocks give the subject line only. Add the trailers that your tooling requires: the repository's commits written by an agent end with a `Co-Authored-By` line and a session line.
- **The plan is scaffolding.** `CLAUDE.md` says to delete a plan once its work has merged. This plan stays until T38 has been run and recorded, because that step exists only here, and the design and the contract stay with it; all three are deleted in the commit that records the live run (git keeps them). The merge of T00 to T37 need not wait for it. This departs from `CLAUDE.md` the way slice 1's plan did, and the decision is recorded under [*Decisions made while planning*](#decisions-made-while-planning).
