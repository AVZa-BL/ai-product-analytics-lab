#!/usr/bin/env python3
"""Replay an implementation plan literally, in a fresh copy of the repository.

usage:
  replay_plan.py PLAN.md --repo REPO --root DIR [--exclude NAME ...] [--compare SANDBOX_ROOT]
                         [--report FILE.json] [--timeout SECONDS] [--keep-going] [--only-lint]

What it does (nothing is typed by a model: every file and command comes out of the document):
  1. DIR is created and filled with `git archive HEAD` of REPO (minus --exclude folders), then
     `git init` and one baseline commit, so the plan's own commits sit on top of it.
  2. The document's fenced blocks are executed in order:
       <!-- file: PATH -->  + fence      write PATH (repository-relative) with the block's text
       <!-- patch: PATH --> + fence      `git apply` the block at the repository root (PATH is the file it edits)
       ```bash                          run it with bash -e from the project folder (a first line `# expect: fail`
                                        says the command must exit non-zero); the project venv, if it
                                        exists by then, is first on PATH. A `cd` inside the block is the
                                        way to run from elsewhere (the commit blocks start with one).
       ```text  starting with `$ cmd`   run cmd the same way; the block ends with `(exit code N)` when N != 0
       ```text  right after a bash block  its recorded output
  3. Recorded outputs are compared after normalisation (paths, durations, tmp names). A difference is
     reported with a diff but is not fatal; a wrong exit status, an unwritable file, a patch that does
     not apply, a git failure is fatal.
  4. At the end `git status` must be clean (every file the plan creates is committed by some task), and,
     with --compare, every tracked file under the project folder must equal the same file in the scratch sandbox.
Exit status: 0 all good; 1 fatal problems; 2 usage error.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import io
from dataclasses import dataclass, field
from pathlib import Path

PROJECT = os.environ.get("PLAN_PROJECT", "analyst-iv-diagnose")      # the project folder the plan builds (commands run from it)
FENCE = re.compile(r"^(`{3,})([^`]*)$")
MARKER = re.compile(r"^<!-- (file|patch): (\S+) -->\s*$")
COPYMARK = re.compile(r"^<!-- copy: (\S+) from (\S+) -->\s*$")
TASK = re.compile(r"^## Task (\S+)")
STEP = re.compile(r"^### (.+?)\s*$")
EXPECT_FAIL = re.compile(r"^#\s*expect:\s*fail\b", re.I | re.M)
EXIT_NOTE = re.compile(r"\n\(exit code (\d+)\)\s*$")
DUMP_DIR: Path | None = None  # --dump-bash: the normalised output of every bash block, one file per plan line
IGNORED_TOP = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mutation"}


@dataclass
class Block:
    kind: str                # file | patch | bash | run | text | other
    body: str
    line: int                # 1-based line of the opening fence
    end_line: int
    path: str | None = None
    info: str = ""
    task: str | None = None
    step: str | None = None
    src: str | None = None


def parse(text: str) -> list[Block]:
    lines = text.split("\n")
    blocks: list[Block] = []
    task = step = None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = TASK.match(line)
        if m:
            task, step = m.group(1), None
        elif line.startswith("## "):          # front matter and closing sections are not part of any task
            task, step = None, None
        m = STEP.match(line)
        if m and not line.startswith("## "):
            step = m.group(1)
        fo = FENCE.match(line)
        if fo:
            fence, info = fo.group(1), fo.group(2).strip()
            j = i + 1
            body: list[str] = []
            while j < len(lines):
                s = lines[j].strip()
                if s and set(s) == {"`"} and len(s) >= len(fence) and lines[j].startswith("`"):
                    break
                body.append(lines[j])
                j += 1
            else:
                raise SystemExit(f"replay: fence opened at line {i + 1} is never closed")
            kind, path, src = "other", None, None
            prev = lines[i - 1] if i else ""
            mm = MARKER.match(prev)
            cm = COPYMARK.match(prev)
            text_body = "\n".join(body)
            if mm:
                kind, path = mm.group(1), mm.group(2)
            elif cm:
                kind, path, src = "copy", cm.group(1), cm.group(2)
            elif info in ("bash", "sh", "shell", "console"):
                kind = "bash"
            elif info in ("text", ""):
                kind = "run" if text_body.startswith("$ ") else "text"
            blocks.append(Block(kind, text_body, i + 1, j + 1, path, info, task, step, src))
            i = j + 1
            continue
        i += 1
    return blocks


def block_digest(blocks: list[Block]) -> str:
    """A short hash of every fenced block of the document (kind, path, source, task, step, text).

    The prose between the blocks is not part of it: a replay stays the replay of a document whose prose changed
    (the sentence that records the replay, for one), and stops being it as soon as one block changes."""
    h = hashlib.sha256()
    for b in blocks:
        h.update(json.dumps([b.kind, b.path, b.src, b.info, b.task, b.step, b.body]).encode("utf-8") + b"\n")
    return h.hexdigest()[:16]


def normalise(text: str, root: Path) -> str:
    r = str(root)
    text = text.replace(r + "/" + PROJECT + "/", "").replace(r + "/", "")
    text = re.sub(r"/tmp/claude-0/\S*?/scratchpad/", "", text)
    text = re.sub(r"\bin \d+(\.\d+)?(ms|s)\b", "in 0.XXs", text)
    text = re.sub(r"(in 0\.XXs) \(\d+:\d\d:\d\d\)", r"\1", text)   # pytest adds (H:MM:SS) from 60 s on
    text = re.sub(r"\((\d+(\.\d+)?)s\)", "(0.XXs)", text)
    text = re.sub(r"pytest-of-\w+/pytest-\d+", "pytest-of-U/pytest-N", text)
    text = re.sub(r"0x[0-9a-f]{6,}", "0xADDR", text)
    # the interpreter's own library path differs from machine to machine (and pytest prints it relative to the
    # working folder): a quote may give it as /usr/lib/python3.N/..., the replay prints another prefix
    text = re.sub(r"""[^\s'"()\[\]<>]*?/lib/(python3\.\d+)/""", r"/usr/lib/\1/", text)
    return "\n".join(ln.rstrip() for ln in text.rstrip("\n").split("\n"))


@dataclass
class Result:
    ok: bool = True
    fatal: list[str] = field(default_factory=list)
    soft: list[str] = field(default_factory=list)
    steps: list[dict] = field(default_factory=list)


def env_for(root: Path) -> dict[str, str]:
    env = dict(os.environ)
    venv = root / PROJECT / ".venv"
    if (venv / "bin").is_dir():
        env["PATH"] = f"{venv / 'bin'}:{env['PATH']}"
        env["VIRTUAL_ENV"] = str(venv)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONHASHSEED"] = "0"  # pytest lists the differing items of a dict in the order of a set: fixed, the excerpts are replayable
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    env["GIT_AUTHOR_NAME"] = env["GIT_COMMITTER_NAME"] = "Plan Replay"
    env["GIT_AUTHOR_EMAIL"] = env["GIT_COMMITTER_EMAIL"] = "replay@example.invalid"
    for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"):
        env.pop(key, None)
    return env


def sh(script: str, cwd: Path, root: Path, timeout: int) -> tuple[int, str]:
    try:
        r = subprocess.run(["bash", "-e", "-c", script], cwd=cwd, env=env_for(root),
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        return 124, out + f"\n[replay: timed out after {timeout}s]"
    return r.returncode, r.stdout + r.stderr


def prepare(repo: Path, root: Path, exclude: list[str]) -> None:
    if root.exists():
        raise SystemExit(f"replay: {root} exists; give a fresh directory")
    root.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(repo), "archive", "HEAD"], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
        members = [m for m in tf.getmembers() if m.name.split("/")[0] not in set(exclude)]
        tf.extractall(root, members=members, filter="data")
    env = env_for(root)
    for cmd in (["git", "init", "-q", "-b", "replay"], ["git", "add", "-A"],
                ["git", "commit", "-q", "-m", "baseline: repository at HEAD, before the plan"]):
        subprocess.run(cmd, cwd=root, env=env, check=True, capture_output=True)
    (root / PROJECT).mkdir(exist_ok=True)


SCRATCH = re.compile(r"/tmp/|scratchpad|/home/user|/root/|/Users/|claude-0|sandbox/analyst-iv|sandbox[0-9]|baseline[0-9]|\bbase[0-9]/|plan2/")
PLACEHOLDER = re.compile(r"\b(?-i:TBD|TODO|FIXME|XXX)\b|fill in|left as an exercise|similar to task|same as task|"
                         r"\.\.\.\s*\((existing|rest|unchanged)|^\s*#\s*\.\.\.\s*$|<your |<insert ", re.I | re.M)


def lint_text(text: str) -> list[str]:
    problems: list[str] = []
    for n, ln in enumerate(text.split("\n"), 1):
        if SCRATCH.search(ln):
            problems.append(f"line {n}: a scratch or absolute path appears: {ln.strip()[:100]!r}")
        if PLACEHOLDER.search(ln):
            problems.append(f"line {n}: placeholder wording: {ln.strip()[:100]!r}")
    return problems


def lint(blocks: list[Block]) -> list[str]:
    problems: list[str] = []
    tasks: dict[str, list[Block]] = {}
    for b in blocks:
        if b.task:
            tasks.setdefault(b.task, []).append(b)
        if b.kind in ("file", "patch", "copy") and b.path:
            if b.path.startswith("/") or ".." in Path(b.path).parts:
                problems.append(f"line {b.line}: path {b.path!r} is not repository-relative")
    for tid, bs in tasks.items():
        if not any(b.kind == "bash" and "git commit" in b.body for b in bs):
            problems.append(f"task {tid}: no bash block with `git commit`")
    if not tasks:
        problems.append("no `## Task` headings found")
    return problems


def run_plan(blocks: list[Block], root: Path, timeout: int, keep_going: bool) -> Result:
    res = Result()
    work = root / PROJECT
    for idx, b in enumerate(blocks):
        if b.task is None:                      # documentation outside the task sections is never executed
            continue
        where = f"line {b.line} (task {b.task}, {b.step or 'no step'})"
        rec: dict = {"line": b.line, "kind": b.kind, "task": b.task, "step": b.step}
        try:
            if b.kind == "file":
                p = root / b.path
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("" if b.end_line - b.line == 1 else b.body + "\n")
                rec["path"] = b.path
            elif b.kind == "copy":
                s_, d_ = root / b.src, root / b.path
                if not s_.is_file():
                    raise RuntimeError(f"copy source {b.src} does not exist at this point of the plan")
                d_.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(s_, d_)
                rec["path"] = b.path
                if b.end_line - b.line > 1:
                    r = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=b.body + "\n", text=True,
                                       cwd=root, env=env_for(root), capture_output=True)
                    if r.returncode != 0:
                        raise RuntimeError(f"patch for the copy {b.path} does not apply: {r.stderr.strip()[:400]}")
            elif b.kind == "patch":
                r = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=b.body + "\n", text=True,
                                   cwd=root, env=env_for(root), capture_output=True)
                rec["path"] = b.path
                if r.returncode != 0:
                    raise RuntimeError(f"patch for {b.path} does not apply: {r.stderr.strip()[:400]}")
            elif b.kind in ("bash", "run"):
                if b.kind == "bash":
                    script, want_fail = b.body, bool(EXPECT_FAIL.search(b.body))
                    recorded = None
                    nxt = blocks[idx + 1] if idx + 1 < len(blocks) else None
                    if nxt is not None and nxt.kind == "text" and nxt.line - b.end_line <= 12:
                        recorded = nxt.body
                else:
                    first, _, rest = b.body.partition("\n")
                    script = first[2:]
                    m = EXIT_NOTE.search("\n" + rest)
                    want_fail = bool(m and int(m.group(1)) != 0)
                    recorded = re.sub(r"(^|\n)\(exit code \d+\)\s*$", "", rest)
                code, out = sh(script, work if work.is_dir() else root, root, timeout)
                if DUMP_DIR is not None and b.kind == "bash":
                    (DUMP_DIR / f"{b.line}.txt").write_text(normalise(out, root))
                rec.update({"command": script[:200], "exit": code, "expected_fail": want_fail})
                if b.kind == "run":
                    rec["rewrite"] = [b.line, b.end_line, first, normalise(out, root), code]
                passed = re.findall(r"\b(\d+) passed\b", out)
                if passed and code == 0:
                    rec["passed"] = int(passed[-1])
                if want_fail and code == 0:
                    raise RuntimeError(f"command was expected to fail but exited 0: {script[:160]!r}\n{out[-600:]}")
                if not want_fail and code != 0:
                    raise RuntimeError(f"command exited {code}: {script[:160]!r}\n{out[-1200:]}")
                if recorded is not None:
                    a, e = normalise(out, root), normalise(recorded, root)
                    if b.kind == "bash":                      # a quoted excerpt: every recorded line, in order
                        it = iter(a.split("\n"))
                        missing = [ln for ln in e.split("\n") if ln.strip() and not any(ln == x for x in it)]
                        if missing:
                            res.soft.append(f"{where}: recorded output lines not found in the replay, first: {missing[0][:160]!r}")
                            rec["output_differs"] = True
                    elif a != e:
                        diff = "\n".join(list(difflib.unified_diff(e.split("\n"), a.split("\n"), "recorded", "replayed",
                                                                   lineterm="", n=2))[:60])
                        res.soft.append(f"{where}: output differs from the recorded one\n{diff}")
                        rec["output_differs"] = True
        except Exception as exc:  # noqa: BLE001 - every failure is reported with its place
            res.ok = False
            res.fatal.append(f"{where}: {exc}")
            rec["fatal"] = str(exc)[:300]
            res.steps.append(rec)
            if not keep_going:
                break
            continue
        res.steps.append(rec)
    return res


def tracked(root: Path, sub: str) -> list[str]:
    out = subprocess.run(["git", "ls-files", sub], cwd=root, env=env_for(root), capture_output=True, text=True).stdout
    return [ln for ln in out.split("\n") if ln]


def final_checks(root: Path, res: Result, compare: Path | None, patched: list[str]) -> None:
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root, env=env_for(root),
                        capture_output=True, text=True).stdout.strip()
    if st:
        res.ok = False
        res.fatal.append("files left uncommitted at the end of the plan (a task forgot to add them):\n" + st[:1500])
    log = subprocess.run(["git", "log", "--oneline", "replay"], cwd=root, env=env_for(root), capture_output=True,
                         text=True).stdout.strip().split("\n")
    res.steps.append({"kind": "git-log", "commits_after_baseline": len(log) - 1, "log": log[:60]})
    if compare is not None:
        mine = set(tracked(root, PROJECT))
        sandbox_files = set()
        base = compare / PROJECT
        for p in base.rglob("*"):
            rel = p.relative_to(compare)
            if p.is_file() and not (set(rel.parts) & IGNORED_TOP) and not any(
                    part.endswith(".egg-info") for part in rel.parts):
                sandbox_files.add(str(rel))
        only_replay = sorted(f for f in mine - sandbox_files if not f.startswith(PROJECT + "/docs/"))
        only_sandbox = sorted(f for f in sandbox_files - mine)
        if only_sandbox:
            # A file that the project's own .gitignore ignores (the demo commands' `out/`) is not
            # something a task forgot to commit: ask git, in the replayed tree, which ones it ignores.
            ignored = subprocess.run(["git", "check-ignore", "--no-index", "--stdin"], input="\n".join(only_sandbox),
                                     cwd=root, env=env_for(root), capture_output=True, text=True).stdout.split("\n")
            only_sandbox = [f for f in only_sandbox if f not in set(ignored)]
        differ = sorted(f for f in mine & sandbox_files if (root / f).read_bytes() != (compare / f).read_bytes())
        for rel in sorted(set(patched)):
            if (root / rel).read_bytes() != (compare / rel).read_bytes():
                differ.append(rel)
        if only_replay or only_sandbox or differ:
            res.ok = False
            res.fatal.append("the replayed tree differs from the sandbox the plan was built from:\n"
                             f"  only in replay: {only_replay[:30]}\n  only in sandbox: {only_sandbox[:30]}\n"
                             f"  contents differ: {differ[:30]}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--repo", help="git repository to archive HEAD from")
    ap.add_argument("--root", help="fresh directory to replay in")
    ap.add_argument("--exclude", action="append", default=[], help="top-level folder of the archive to leave out")
    ap.add_argument("--compare", help="sandbox root whose project folder the replayed tree must equal")
    ap.add_argument("--report", help="write a JSON report here")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--keep-going", action="store_true", help="continue after a fatal problem")
    ap.add_argument("--only-lint", action="store_true")
    ap.add_argument("--dump-bash", help="write the normalised output of every bash block to DIR/<plan line>.txt (to hand-edit a quoted excerpt)")
    ap.add_argument("--rewrite", help="write the plan here with the recorded output of every `$ cmd` block replaced by the replayed output")
    a = ap.parse_args()
    global DUMP_DIR
    if a.dump_bash:
        DUMP_DIR = Path(a.dump_bash).resolve()
        DUMP_DIR.mkdir(parents=True, exist_ok=True)
    plan_text = Path(a.plan).read_text()
    blocks = parse(plan_text)
    problems = lint_text(plan_text) + lint(blocks)
    kinds = {k: sum(1 for b in blocks if b.kind == k) for k in ("file", "patch", "copy", "bash", "run", "text", "other")}
    print(f"parsed {len(blocks)} blocks: {kinds}; tasks: {sorted({b.task for b in blocks if b.task})}")
    for p in problems:
        print("LINT", p)
    if a.only_lint:
        return 1 if problems else 0
    if not a.repo or not a.root:
        print("--repo and --root are required unless --only-lint", file=sys.stderr)
        return 2
    root = Path(a.root).resolve()
    prepare(Path(a.repo), root, a.exclude)
    res = run_plan(blocks, root, a.timeout, a.keep_going)
    if res.ok:
        final_checks(root, res, Path(a.compare).resolve() if a.compare else None,
                     [b.path for b in blocks if b.kind == "patch"])
    res.fatal = [f"LINT {p}" for p in problems] + res.fatal
    res.ok = res.ok and not problems
    ran = sum(1 for s in res.steps if s.get("kind") in ("bash", "run"))
    wrote = sum(1 for s in res.steps if s.get("kind") == "file")
    patched = sum(1 for s in res.steps if s.get("kind") == "patch")
    copied = sum(1 for s in res.steps if s.get("kind") == "copy")
    # the whole-suite command (pytest with no path) that ran last: its count is the suite at the end of the plan
    whole = [s["passed"] for s in res.steps if "passed" in s and "tests/" not in s.get("command", "") and "pytest" in s.get("command", "")]
    digest = block_digest(blocks)
    print(f"replayed: {wrote} files written, {copied} files copied, {patched} patches applied, {ran} commands run, "
          f"{len(res.soft)} output difference(s), {len(res.fatal)} fatal problem(s); "
          f"whole suite at the end: {whole[-1] if whole else 'none'} passed; blocks digest {digest}")
    for s in res.soft:
        print("DIFF", s)
    for f in res.fatal:
        print("FATAL", f)
    if a.rewrite:
        lines = plan_text.split("\n")
        changed = 0
        for s_ in sorted((s_ for s_ in res.steps if "rewrite" in s_), key=lambda s_: -s_["rewrite"][0]):
            start, end, first, actual, code = s_["rewrite"]
            body = [first] + (actual.split("\n") if actual else [])
            if code != 0:
                body.append(f"(exit code {code})")
            if lines[start:end - 1] != body:
                lines[start:end - 1] = body
                changed += 1
        Path(a.rewrite).write_text("\n".join(lines))
        print(f"rewrite: {changed} recorded output block(s) replaced; written to {a.rewrite}")
    if a.report:
        Path(a.report).write_text(json.dumps({
            "ok": res.ok, "fatal": res.fatal, "soft": res.soft, "steps": res.steps, "digest": digest,
            "files": wrote + copied, "patches": patched, "commands": ran, "tests": whole[-1] if whole else None,
        }, indent=1))
    return 0 if res.ok else 1


if __name__ == "__main__":
    sys.exit(main())
