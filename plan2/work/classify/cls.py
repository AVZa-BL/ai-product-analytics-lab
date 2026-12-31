#!/usr/bin/env python3
"""Helper for classifying surviving mutants in a private scratch copy of the sandbox.

Never writes into the sandbox. Standard library only; run it as `python3 -I cls.py ...`.

  prep  DEST                    copy README.md, pyproject.toml, docs/, src/, tests/ of the sandbox into DEST
  show  RESULTS ID [N]          the mutant as a diff with N lines of context (default 8), from the sandbox text
  apply DEST RESULTS ID         write the mutant into DEST/src (every other file of DEST/src stays as it is)
  reset DEST                    put every file of DEST/src back to the sandbox text
  test  DEST [pytest args...]   run pytest in DEST (the sandbox interpreter, PYTHONPATH=DEST/src, the tool's
                                options: -p no:cacheprovider -q -o addopts= ); prints the package path first
  run   DEST FILE.py [args...]  run a Python script with the sandbox interpreter, PYTHONPATH=DEST/src, cwd DEST

The mutant ids and edits are those of work/mut/.../results.jsonl (edits = [start, end, new text] in
characters of the original file, applied the way mutate_run.apply_edits does).
"""
from __future__ import annotations

import difflib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SANDBOX = P2 / "sandbox2" / "analyst-iv-diagnose"
PYTHON = SANDBOX / ".venv" / "bin" / "python"
PACKAGE = "analyst_iv_diagnose"
ITEMS = ("README.md", "pyproject.toml", "docs", "src", "tests")
IGNORE = shutil.ignore_patterns("__pycache__", "*.egg-info", "*.pyc", ".pytest_cache", ".mut_tmp")


def row_of(results: Path, mutant_id: str) -> dict:
    with open(results, encoding="utf-8") as handle:
        for line in handle:
            if mutant_id in line:
                row = json.loads(line)
                if row["id"] == mutant_id:
                    return row
    raise SystemExit(f"no mutant with id {mutant_id!r} in {results}")


def apply_edits(text: str, edits) -> str:
    out, pos = [], 0
    for a, b, new in sorted(edits, key=lambda e: (e[0], e[1])):
        out.append(text[pos:a])
        out.append(new)
        pos = b
    out.append(text[pos:])
    return "".join(out)


def mutated_text(row: dict) -> tuple[str, str]:
    path = SANDBOX / "src" / row["module"]
    original = path.read_text(encoding="utf-8", newline="")
    mutated = apply_edits(original, row["edits"])
    compile(mutated, str(path), "exec")
    return original, mutated


def cmd_prep(dest: Path) -> None:
    if dest.exists():
        raise SystemExit(f"{dest} exists; remove it first")
    dest.mkdir(parents=True)
    for item in ITEMS:
        source = SANDBOX / item
        if source.is_dir():
            shutil.copytree(source, dest / item, ignore=IGNORE)
        else:
            shutil.copy2(source, dest / item)
    print(f"prepared {dest}")


def cmd_show(results: Path, mutant_id: str, context: int) -> None:
    row = row_of(results, mutant_id)
    original, mutated = mutated_text(row)
    diff = difflib.unified_diff(
        original.splitlines(keepends=True), mutated.splitlines(keepends=True),
        f"a/{row['module']}", f"b/{row['module']}", n=context)
    print(f"id: {row['id']}\nfunction: {row['function']}  status: {row['status']}  "
          f"selected tests: {row.get('tests_selected')}  killed_by: {row.get('killed_by')}")
    print("".join(diff))


def cmd_apply(dest: Path, results: Path, mutant_id: str) -> None:
    row = row_of(results, mutant_id)
    _, mutated = mutated_text(row)
    (dest / "src" / row["module"]).write_text(mutated, encoding="utf-8", newline="")
    print(f"applied {mutant_id}")


def cmd_reset(dest: Path) -> None:
    n = 0
    for path in (SANDBOX / "src" / PACKAGE).rglob("*.py"):
        target = dest / "src" / path.relative_to(SANDBOX / "src")
        if not target.exists() or target.read_bytes() != path.read_bytes():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            n += 1
    print(f"reset {n} file(s)")


def env_of(dest: Path) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTEST_ADDOPTS")}
    tmp = dest / ".mut_tmp"
    tmp.mkdir(exist_ok=True)
    env.update(PYTHONPATH=str(dest / "src"), PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", TMPDIR=str(tmp))
    return env


def cmd_test(dest: Path, args: list[str]) -> int:
    env = env_of(dest)
    probe = subprocess.run([str(PYTHON), "-c", f"import {PACKAGE} as p; print(p.__file__)"],
                           cwd=dest, env=env, text=True, capture_output=True)
    got = Path(probe.stdout.strip()).resolve() if probe.stdout.strip() else None
    want = (dest / "src" / PACKAGE / "__init__.py").resolve()
    if got != want:
        raise SystemExit(f"{PACKAGE} was imported from {got}, not from the copy {want}\n{probe.stderr[-400:]}")
    print(f"package: {want}", flush=True)
    base = [str(PYTHON), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-o", "addopts=",
            f"--basetemp={dest / '.mut_tmp' / 'base'}"]
    return subprocess.run(base + args, cwd=dest, env=env).returncode


def cmd_run(dest: Path, script: Path, args: list[str]) -> int:
    return subprocess.run([str(PYTHON), str(script.resolve()), *args], cwd=dest, env=env_of(dest)).returncode


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, rest = argv[1], argv[2:]
    if cmd == "prep" and len(rest) == 1:
        cmd_prep(Path(rest[0]))
    elif cmd == "show" and len(rest) in (2, 3):
        cmd_show(Path(rest[0]), rest[1], int(rest[2]) if len(rest) == 3 else 8)
    elif cmd == "apply" and len(rest) == 3:
        cmd_apply(Path(rest[0]), Path(rest[1]), rest[2])
    elif cmd == "reset" and len(rest) == 1:
        cmd_reset(Path(rest[0]))
    elif cmd == "test" and rest:
        return cmd_test(Path(rest[0]), rest[1:])
    elif cmd == "run" and len(rest) >= 2:
        return cmd_run(Path(rest[0]), Path(rest[1]), rest[2:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
