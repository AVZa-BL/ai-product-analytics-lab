#!/usr/bin/env python3
"""Check that file blocks quoted in plan sections equal the sandbox files.

usage: check_sections.py [--latest-per-file] FILE.md [FILE.md ...]     (env PLAN_SANDBOX overrides the root)
Looks for `<!-- file: PATH -->` immediately followed by a fenced block and compares the block with
the file at PATH in the sandbox; `<!-- patch: PATH -->` blocks are compared with the diff between
baseline/PATH (env PLAN_BASELINE) and the sandbox's PATH, and a path may be patched only once. With --latest-per-file the files are read in the order given and
only the last block quoted for each path is compared (earlier quotes of a file that a later task
edits are reported as superseded, not as errors). A file that is quoted (a file block, the destination of a copy, the new side of a patch) must end with exactly one newline, or be
empty: the plan writes it back with one, so a file with none or with a blank line at the end could not be reproduced.
A file that a later `- Delete` line names (a later position in the same document, or a later document) is not quoted any more: its block is dropped and the file must be gone from the sandbox.
Exit 1 on any mismatch or missing file.
The prose of a section (everything outside the fenced blocks) must not describe how the plan was produced: a phrase of PROCESS below is a problem.
A number cited after the word contract in that prose must be a heading number of the committed contract (CITE below): the writers' CONTRACT.md
is not in the repository, and its numbering differs from the committed one from section 3 on.
"""
import difflib
import os
import re
import sys
from pathlib import Path

DEFAULT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox"
ROOT = Path(os.environ.get("PLAN_SANDBOX", DEFAULT)).resolve()
BASELINE = Path(os.environ.get("PLAN_BASELINE", DEFAULT.rsplit("/", 1)[0] + "/baseline")).resolve()
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)


# Phrases that only make sense to someone who watched the plan being built; the finished plan is read by people
# who have the repository, the design and the plan. Prose only: the fenced blocks are not scanned.
PROCESS = re.compile(
    r"\bwriters? of this section\b|\bby the writer\b|\bthe writer (?:could|did|ran|had|wrote|said|chose)\b"
    r"|\bthis plan was built\b|\bnotes? (?:of|for) this plan\b|\bthe notes this plan\b"
    r"|\bstub(?:'s|s'| file| comment)|\bcontract'?s? stubs?\b|\bstubs? (?:of|in) the (?:contract|package)\b"
    r"|\b(?:the|a) shared sandbox\b|\bthe sandbox\b|\btask entry\b|\bthe entry (?:says|lists|names)\b"
    r"|\bground notes?\b|\bthe oracle\b|\bfinal\.json\b|\bdecisions\.txt\b|\bthe integrator\b|\bthe lead\b"
    r"|\brun first against\b|\bas first written\b|\bthe (?:list|record|catalogue) (?:grew|was run again|was then run)\b"
    r"|\bthe files as they (?:stood|were) before\b|\bhad been named\b|\bput back as they had been\b"
    r"|\bthe first run of the list\b|\bon the first run\b|\b(?:changes?|list) of the first run\b|\bat first\b"
    r"|\bafter the list (?:was|above)\b|\bonce the list was\b|\bthe list was whole\b|\bthe list showed\b"
    r"|\b(?:before|after) the cuts\b|\b(?:was|were) tuned\b|\btuned until\b|\bwere counted again\b|\bin two passes\b"
    r"|\b(?:more|further|other) changes were (?:made|added)\b|\b(?:\w+ )?changes were added\b|\b(?:was|were) then (?:cut|added|undone|tried|run)\b"
    r"|\bwas run again\b|\bwere run again\b|\bhad been tried\b|\bwere made after\b|\bfirst version of the tests\b|\bthe first \d+ changes\b"
    r"|\bthe machine that built\b|\bbuilt the plan\b",
    re.I,
)


DELETE = re.compile(r"^- Delete[^:\n]*:(.*)$", re.M)
CONTRACT_FILE = Path(
    os.environ.get("PLAN_CONTRACT", str(ROOT.parent / "base" / "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"))
)
_NUM = r"\d+(?:\.\d+)?"
CITE = re.compile(r"\bcontracts? (" + _NUM + r"(?:(?:, | and | to |, and )" + _NUM + r")*)")


def committed_numbers():
    """The section numbers of the committed contract's headings, or None when the file is not there."""
    try:
        text = CONTRACT_FILE.read_text(encoding="utf-8")
    except OSError:
        return None
    return {m.group(2) for m in re.finditer(r"^(#{2,3}) (" + _NUM + r")[. ]", text, re.M)}


def prose_lines(text: str):
    """Yield (line number, line) for the lines outside the fenced blocks."""
    fence = None
    for n, line in enumerate(text.split("\n"), 1):
        m = re.match(r"^(`{3,})", line)
        if fence is None:
            if m:
                fence = m.group(1)
                continue
            yield n, line
        elif line.strip() == fence:
            fence = None


def one_newline(text: str) -> bool:
    return text == "" or (text.endswith("\n") and not text.endswith("\n\n"))


def main() -> int:
    args = sys.argv[1:]
    latest = "--latest-per-file" in args
    names = [a for a in args if not a.startswith("--")]
    blocks = []  # (doc, path, body, kind, src, offset in the document)
    for name in names:
        for m in BLOCK.finditer(Path(name).read_text()):
            blocks.append((name, m.group("path"), m.group("body") or "", m.group("kind"), m.group("src"), m.start()))
    bad = 0
    sections = committed_numbers()
    for name in names:
        for n, line in prose_lines(Path(name).read_text()):
            for m in PROCESS.finditer(line):
                print(f"PROCESS  {name}:{n}: {m.group(0)!r} describes how the plan was produced; say what is true of the project instead")
                bad += 1
            for m in CITE.finditer(line):
                for num in re.findall(_NUM, m.group(1)):
                    if sections is not None and num not in sections:
                        print(f"CITE     {name}:{n}: 'contract {num}' is no section of the committed contract; cite one that is, or the task that adds the thing")
                        bad += 1
    superseded = 0
    if latest:
        last = {}
        for i, (_, path, _, kind, _, _) in enumerate(blocks):
            last[(kind, path)] = i
        superseded = len(blocks) - len(last)
        blocks = [b for i, b in enumerate(blocks) if last[(b[3], b[1])] == i]
        # A file that a later section lists under "- Delete" is not quoted any more: it must be gone from the sandbox.
        deleted = {}
        for k, name in enumerate(names):
            if name.endswith(".tpl.md"):
                continue
            for m in DELETE.finditer(Path(name).read_text()):
                for path in re.findall(r"`([^`]+)`", m.group(1)):
                    deleted[path] = (k, m.start())
        kept = []
        for b in blocks:
            if b[0] in names and deleted.get(b[1], (-1, -1)) > (names.index(b[0]), b[5]):
                superseded += 1
                if (ROOT / b[1]).exists():
                    print(f"STILL    {names[deleted[b[1]][0]]}: {b[1]} is deleted by a later section but is in the sandbox")
                    bad += 1
            else:
                kept.append(b)
        blocks = kept
    patched = {}
    for doc, path, body, kind, src, _ in blocks:
        if kind == "copy":
            a, b = ROOT / src, ROOT / path
            if not a.is_file() or not b.is_file():
                print(f"MISSING  {doc}: copy {path} from {src} (source {a.is_file()}, destination {b.is_file()})")
                bad += 1
                continue
            want = "".join(difflib.unified_diff(a.read_text().splitlines(keepends=True), b.read_text().splitlines(keepends=True),
                                                fromfile=f"a/{path}", tofile=f"b/{path}", n=3))
            if not one_newline(b.read_text()):
                print(f"NEWLINE  {doc}: {path} must end with exactly one newline")
                bad += 1
            elif want.rstrip("\n") != body.rstrip("\n"):
                print(f"DIFFERS  {doc}: copy {path} from {src}")
                bad += 1
            continue
        if kind == "patch":
            patched[path] = patched.get(path, 0) + 1
            old, new = BASELINE / path, ROOT / path
            if not old.is_file() or not new.is_file():
                print(f"MISSING  {doc}: patch {path} (baseline {old.is_file()}, sandbox {new.is_file()})")
                bad += 1
                continue
            want = "".join(difflib.unified_diff(old.read_text().splitlines(keepends=True),
                                                new.read_text().splitlines(keepends=True),
                                                fromfile=f"a/{path}", tofile=f"b/{path}", n=3))
            if not one_newline(new.read_text()):
                print(f"NEWLINE  {doc}: {path} must end with exactly one newline")
                bad += 1
            elif want.rstrip("\n") != body.rstrip("\n"):
                print(f"DIFFERS  {doc}: patch {path}")
                bad += 1
            continue
        p = ROOT / path
        if not p.is_file():
            print(f"MISSING  {doc}: {path}")
            bad += 1
        elif not one_newline(p.read_text()):
            print(f"NEWLINE  {doc}: {path} must end with exactly one newline")
            bad += 1
        elif p.read_text().rstrip("\n") != body.rstrip("\n"):
            print(f"DIFFERS  {doc}: {path}")
            bad += 1
    for path, n in patched.items():
        if n > 1:
            print(f"TWICE    {path} is patched {n} times; a path may be patched in one task only")
            bad += 1
    extra = f", {superseded} superseded by a later quote" if latest else ""
    print(f"{len(blocks)} file blocks checked{extra}, {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
