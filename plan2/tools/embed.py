#!/usr/bin/env python3
"""Expand markers in a plan-section template so the plan quotes tested code and real output.

usage: embed.py TEMPLATE.md > SECTION.md          (env PLAN_SANDBOX overrides the sandbox root)

Markers (each alone on its line):
  @@FILE <path relative to the sandbox root>@@
      the file's current content as a fenced block, preceded by <!-- file: <path> -->
  @@INCLUDE <absolute path> [lines=A-B]@@
      a text file (for example a saved failing-test output) as a fenced block
  @@RUN <command> [expect-fail]@@
      runs the command from the project folder (analyst-iv-diagnose/, env PLAN_PROJECT) with the project venv first on PATH and shows
      "$ <command>" plus its real output. A non-zero exit aborts unless expect-fail is given.
  @@CMD <command> [expect-fail]@@
      shows the command as a ```bash block, WITHOUT running it (for a command whose recorded output
      is quoted separately, such as the failing run before the implementation exists). With
      expect-fail the block's first line is "# expect: fail", which the replay tool obeys.
  @@PATCH <path relative to the sandbox root>@@
      the unified diff (a/PATH, b/PATH) between baseline/PATH (the repository file as it is today;
      env PLAN_BASELINE) and the sandbox's PATH, preceded by <!-- patch: PATH -->, for edits to files
      outside the new project (the CI workflow, the root README). `git apply` takes it as it stands.
  @@COPY <src path> <dest path>@@
      a file copied from slice 1 and adapted: `<!-- copy: DEST from SRC -->` followed by the unified diff (a/DEST, b/DEST)
      between the sandbox's SRC and its DEST (an empty block when they are equal). Both paths are relative to the sandbox root.
      The executor copies SRC to DEST and applies the diff; a task chooses COPY for a file whose diff is short and FILE for one that is mostly new.
  @@MUTATIONS@@
      (no argument; Step 5 only) the first paragraph of a task's evidence record: the number of hand-made changes
      of the task, how many a test refused and how many none did. It is made from the writer's own list, the file
      work/<task>/mutations.json (a list of {change, caught_by, caught}; env PLAN_WORK is the folder that holds the
      per-task folders), for the task named by the template's file name (T05.tpl.md is T05), so that no number of
      the paragraph is typed.
Paths of the sandbox are removed from output and durations are normalised, so the document
can be diffed and re-run.
"""
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox"
PROJECT = os.environ.get("PLAN_PROJECT", "analyst-iv-diagnose")
ROOT = Path(os.environ.get("PLAN_SANDBOX", DEFAULT)).resolve()
BASELINE = Path(os.environ.get("PLAN_BASELINE", DEFAULT.rsplit("/", 1)[0] + "/baseline")).resolve()
LANG = {".py": "python", ".toml": "toml", ".yml": "yaml", ".yaml": "yaml", ".md": "markdown",
        ".json": "json", ".csv": "csv", ".sh": "bash", ".txt": "text", ".cfg": "ini", ".ini": "ini"}
MARK = re.compile(r"^@@(FILE|INCLUDE|RUN|CMD|PATCH|COPY)\s+(.+?)@@[ \t]*$")
NOARG = re.compile(r"^@@(MUTATIONS)@@[ \t]*$")
WORK = Path(os.environ.get("PLAN_WORK", str(Path(DEFAULT).parent / "work")))


def fence(body: str, lang: str = "") -> str:
    longest = max([len(m) for m in re.findall(r"`+", body)] + [2])
    f = "`" * (longest + 1)
    if body.rstrip("\n") == "":
        return f"{f}{lang}\n{f}"          # an empty file is a fence with no line between the markers
    return f"{f}{lang}\n{body.rstrip(chr(10))}\n{f}"


def normalise(text: str) -> str:
    text = text.replace(str(ROOT) + "/" + PROJECT + "/", "").replace(str(ROOT) + "/", "")
    text = re.sub(r"/tmp/claude-0/\S*?/scratchpad/", "", text)
    text = re.sub(r"\bin \d+(\.\d+)?s\b", "in 0.XXs", text)          # pytest summary
    text = re.sub(r"(in 0\.XXs) \(\d+:\d\d:\d\d\)", r"\1", text)   # pytest adds (H:MM:SS) from 60 s on
    text = re.sub(r"\((\d+(\.\d+)?)s\)", "(0.XXs)", text)
    return text


def do_file(arg: str) -> str:
    rel = arg.strip()
    p = ROOT / rel
    if not p.is_file():
        sys.exit(f"embed: FILE not found: {rel}")
    return f"<!-- file: {rel} -->\n" + fence(p.read_text(), LANG.get(p.suffix, ""))


def do_include(arg: str) -> str:
    parts = arg.split()
    p = Path(parts[0])
    if not p.is_file():
        sys.exit(f"embed: INCLUDE not found: {p}")
    lines = p.read_text().splitlines()
    for extra in parts[1:]:
        m = re.fullmatch(r"lines=(\d+)-(\d+)", extra)
        if m:
            lines = lines[int(m.group(1)) - 1:int(m.group(2))]
    return fence(normalise("\n".join(lines)), "text")


def do_run(arg: str) -> str:
    expect_fail = arg.rstrip().endswith(" expect-fail")
    cmd = arg.rstrip()[: -len(" expect-fail")] if expect_fail else arg.strip()
    work = ROOT / PROJECT
    env = dict(os.environ)
    venv = work / ".venv"
    env["PATH"] = f"{venv / 'bin'}:{env['PATH']}"
    env["VIRTUAL_ENV"] = str(venv)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTEST_ADDOPTS"] = "-p no:cacheprovider"      # sandbox runs must not write caches that parallel writers share
    env["RUFF_NO_CACHE"] = "true"
    r = subprocess.run(["bash", "-c", cmd], cwd=work, env=env, capture_output=True, text=True)
    out = normalise((r.stdout + r.stderr).rstrip("\n"))
    if r.returncode != 0 and not expect_fail:
        sys.exit(f"embed: command failed (exit {r.returncode}): {cmd}\n{out}")
    tail = f"\n(exit code {r.returncode})" if r.returncode != 0 else ""
    return fence(f"$ {cmd}\n{out}{tail}", "text")


def do_cmd(arg: str) -> str:
    expect_fail = arg.rstrip().endswith(" expect-fail")
    cmd = arg.rstrip()[: -len(" expect-fail")] if expect_fail else arg.strip()
    return fence(("# expect: fail\n" if expect_fail else "") + cmd, "bash")


def patch_text(rel: str) -> str:
    old, new = BASELINE / rel, ROOT / rel
    if not old.is_file():
        sys.exit(f"embed: PATCH baseline not found: {old} (a new file is quoted with FILE, not PATCH)")
    if not new.is_file():
        sys.exit(f"embed: PATCH sandbox file not found: {new}")
    diff = difflib.unified_diff(old.read_text().splitlines(keepends=True), new.read_text().splitlines(keepends=True),
                                fromfile=f"a/{rel}", tofile=f"b/{rel}", n=3)
    text = "".join(diff)
    if not text:
        sys.exit(f"embed: PATCH {rel}: the sandbox file equals the baseline; nothing to patch")
    return text.rstrip("\n")


def do_patch(arg: str) -> str:
    rel = arg.strip()
    return f"<!-- patch: {rel} -->\n" + fence(patch_text(rel), "diff")


def do_copy(arg: str) -> str:
    parts = arg.split()
    if len(parts) != 2:
        sys.exit(f"embed: COPY takes a source and a destination path: {arg!r}")
    src_rel, dest_rel = parts
    src, dest = ROOT / src_rel, ROOT / dest_rel
    if not src.is_file() or not dest.is_file():
        sys.exit(f"embed: COPY needs both files in the sandbox: {src_rel} ({src.is_file()}), {dest_rel} ({dest.is_file()})")
    diff = "".join(difflib.unified_diff(src.read_text().splitlines(keepends=True), dest.read_text().splitlines(keepends=True),
                                        fromfile=f"a/{dest_rel}", tofile=f"b/{dest_rel}", n=3)).rstrip("\n")
    return f"<!-- copy: {dest_rel} from {src_rel} -->\n" + fence(diff, "diff")


def do_mutations(template: Path) -> str:
    found = re.match(r"(T\d\d)", template.name)
    if not found:
        sys.exit(f"embed: MUTATIONS needs a template named like T05.tpl.md, not {template.name}")
    task = found.group(1)
    path = WORK / task / "mutations.json"
    if not path.is_file():
        sys.exit(f"embed: MUTATIONS needs the writer's list of hand-made changes at {path}")
    try:
        listed = json.loads(path.read_text())
    except ValueError:
        listed = None
    if not (isinstance(listed, list) and listed and all(
            isinstance(c, dict) and isinstance(c.get("change"), str) and isinstance(c.get("caught_by"), str)
            and isinstance(c.get("caught"), bool) for c in listed)):
        sys.exit(f"embed: {path} must be a non-empty JSON list of objects with a change (text), a caught_by (text) and a caught (true or false)")
    changes = len(listed)
    left = sum(1 for c in listed if not c["caught"])
    refused = changes - left
    head = (
        f"The writers made **{changes:,} hand-made change{'' if changes == 1 else 's'}** to the code of this task, after it was written: "
        "each on its own, on a private copy, with the task's tests run against it and the change undone."
    )
    if left == 0:
        return f"{head} Every one was refused by at least one test."
    verb = "was" if left == 1 else "were"
    return (
        f"{head} {refused:,} were refused by at least one test and {left} {verb} refused by no test; "
        f"the {left} {'is' if left == 1 else 'are'} listed below with the reason given for it."
    )


def main() -> None:
    out = []
    for line in Path(sys.argv[1]).read_text().splitlines():
        if NOARG.match(line):
            out.append(do_mutations(Path(sys.argv[1])))
            continue
        m = MARK.match(line)
        if not m:
            if line.startswith("@@"):
                sys.exit(f"embed: a line that starts with @@ is not a marker (a marker stands alone on its line): {line[:70]!r}")
            out.append(line)
            continue
        kind, arg = m.groups()
        out.append({"FILE": do_file, "INCLUDE": do_include, "RUN": do_run, "CMD": do_cmd, "PATCH": do_patch, "COPY": do_copy}[kind](arg))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
