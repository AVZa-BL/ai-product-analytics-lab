#!/usr/bin/env python3
"""Rewrite the evidence text of Step 5 of one task, in its template and in its section together.

The evidence text is what follows the line `@@MUTATIONS@@` of sections/Tnn.tpl.md, up to the blank line before `### Step 6`. In sections/Tnn.md the
same text follows the paragraph that `@@MUTATIONS@@` expands to. Both files are changed with the same replacement, so that they stay equal there.

usage:
  tool.py show    Tnn            print the evidence text of the task as it is now
  tool.py edit    Tnn EDITS      change the evidence text by the edit blocks of the file EDITS (see below), in the template and in the section; the first call saves the originals
  tool.py apply   Tnn NEWFILE    replace the whole evidence text by the text of NEWFILE (same effect, for a text written whole)
  tool.py check   Tnn            compare the text now with the saved original and print what has to be judged (word diff, numbers, names, history phrases)
  tool.py restore Tnn            put the saved originals back

EDITS: a text file of blocks like
<<<<<<< OLD
text copied exactly from `show`; it must occur exactly once in the evidence text as it is when this block is applied
=======
the text that replaces it (it may be empty: nothing between the ======= line and the >>>>>>> NEW line)
>>>>>>> NEW
The blocks are applied in the order written, each to the result of the one before; anything outside the blocks but blank lines is refused.
NEWFILE: paragraphs of one line each, one blank line between them, no heading, no fence, no `@@`, no `<!--`.
Env STEP5_P2 overrides the plan folder (the tests of this tool use a copy).
"""
import difflib
import os
import re
import sys
from pathlib import Path

P2 = Path(os.environ.get("STEP5_P2", Path(__file__).resolve().parents[2]))
SECTIONS = P2 / "sections"
BACKUP = P2 / "work" / "patches" / "step5-backup"
MARK = "@@MUTATIONS@@"
HEAD = "### Step 5, evidence"
NEXT = "### Step 6"

# Phrases that tell how the list of changes or the tests came to be (they are in check_sections.py's PROCESS as well once this work is done).
HISTORY = re.compile(
    r"\bthe first run of the list\b|\bon the first run\b|\b(?:changes?|list) of the first run\b|\bat first\b"
    r"|\bafter the list (?:was|above)\b|\bonce the list was\b|\bthe list was whole\b|\bthe list showed\b"
    r"|\b(?:before|after) the cuts\b|\b(?:was|were) tuned\b|\btuned until\b|\bwere counted again\b|\bin two passes\b"
    r"|\b(?:more|further|other) changes were (?:made|added)\b|\b(?:\w+ )?changes were added\b|\b(?:was|were) then (?:cut|added|undone|tried|run)\b"
    r"|\bwas run again\b|\bwere run again\b|\bhad been tried\b|\bwere made after\b|\bfirst version of the tests\b|\bthe first \d+ changes\b"
    r"|\bthe machine that built\b|\bbuilt the plan\b|\bnow refuses\b|\bnow records\b",
    re.I,
)
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
# What an edit that removes a clause can leave behind: a sentence or clause that ends in a function word, or two marks in a row.
ARTIFACT = re.compile(r"\b(?:and|or|but|the|a|an|of|to|with|by|for|in|on|at|as|that|which|is|are|was|were|from|than|then|both|each)[.;:)]|[,;:] ?[.;:]|\( ?\)|\(\s*[,;]|[,;] ?\)", re.I)


def die(message: str) -> None:
    print("ERROR:", message)
    sys.exit(2)


def locate(tpl: str) -> tuple[int, int, str]:
    """(start, end, text): the evidence text of a template; the slice tpl[start:end] is the text and the newline that ends it."""
    if tpl.count(HEAD) != 1 or tpl.count("\n" + MARK + "\n") != 1:
        die("the template does not hold one Step 5 heading and one @@MUTATIONS@@ line")
    head = tpl.index(HEAD)
    start = tpl.index("\n" + MARK + "\n", head) + len(MARK) + 2
    end = tpl.index("\n" + NEXT, start)
    return start, end, tpl[start:end].rstrip("\n")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".step5tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def validate(new: str, old: str = "") -> None:
    if new.count("  ") > old.count("  "):
        die("the new text has a double space that the old text had not")
    if len(re.findall(r" [.,;:)]", new)) > len(re.findall(r" [.,;:)]", old)):
        die("the new text has a space before a punctuation mark that the old text had not")
    if not new.strip():
        die("the new text is empty")
    for number, line in enumerate(new.split("\n"), 1):
        if line.startswith(("#", "```", "~~~")) or "@@" in line or "<!--" in line:
            die(f"line {number} of the new text holds a heading, a fence or a marker")
        if line != line.rstrip():
            die(f"line {number} of the new text ends with a space")
    if "\n\n\n" in new:
        die("more than one blank line between paragraphs")


def paths(task: str) -> tuple[Path, Path]:
    return SECTIONS / f"{task}.tpl.md", SECTIONS / f"{task}.md"


def show(task: str) -> int:
    tpl_path, md_path = paths(task)
    _, _, text = locate(read(tpl_path))
    count = read(md_path).count(text)
    print(text)
    print(f"\n[{len(text)} characters; the section holds this text {count} time(s)]")
    return 0 if count == 1 else 1


EDIT_BLOCK = re.compile(r"<<<<<<< OLD\n(.*?)\n=======\n(.*?)\n?>>>>>>> NEW", re.S)


def edit(task: str, editsfile: str) -> int:
    tpl_path, _ = paths(task)
    _, _, block = locate(read(tpl_path))
    text = read(Path(editsfile))
    pairs = EDIT_BLOCK.findall(text)
    if not pairs:
        die("no edit block in the file")
    if EDIT_BLOCK.sub("", text).strip():
        die("text outside the edit blocks")
    new = block
    for number, (old, replacement) in enumerate(pairs, 1):
        if not old:
            die(f"edit {number}: the old text is empty")
        found = new.count(old)
        if found != 1:
            die(f"edit {number}: the old text occurs {found} times in the evidence text (it must occur once): {old[:70]!r}")
        new = new.replace(old, replacement, 1)
    return replace_block(task, new)


def apply(task: str, newfile: str) -> int:
    return replace_block(task, read(Path(newfile)).strip("\n"))


def replace_block(task: str, new: str) -> int:
    tpl_path, md_path = paths(task)
    tpl, md = read(tpl_path), read(md_path)
    start, end, old = locate(tpl)
    validate(new, old)
    if md.count(old) != 1:
        die(f"the section {md_path.name} does not hold the evidence text of the template exactly once ({md.count(old)} times)")
    BACKUP.mkdir(parents=True, exist_ok=True)
    for path, text in ((tpl_path, tpl), (md_path, md)):
        if not (BACKUP / path.name).exists():
            (BACKUP / path.name).write_text(text, encoding="utf-8")
    write(tpl_path, tpl[:start] + new + "\n" + tpl[end:])
    write(md_path, md.replace(old, new))
    print(f"{task}: evidence text replaced in {tpl_path.name} and {md_path.name} ({len(old)} -> {len(new)} characters)")
    return 0


def words(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def word_diff(old: str, new: str) -> str:
    a, b = words(old), words(new)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            run = a[i1:i2]
            out.append(" ".join(run) if len(run) <= 14 else " ".join(run[:7]) + " [...] " + " ".join(run[-7:]))
        else:
            if i2 > i1:
                out.append("[-" + " ".join(a[i1:i2]) + "-]")
            if j2 > j1:
                out.append("{+" + " ".join(b[j1:j2]) + "+}")
    return " ".join(out)


def numbers(text: str) -> list[str]:
    return [n.rstrip(",") for n in NUMBER.findall(text)]


def names(text: str) -> list[str]:
    return re.findall(r"`([^`]+)`", text)


def check(task: str) -> int:
    tpl_path, md_path = paths(task)
    tpl, md = read(tpl_path), read(md_path)
    _, _, now = locate(tpl)
    problems = 0
    saved_tpl, saved_md = BACKUP / tpl_path.name, BACKUP / md_path.name
    if not saved_tpl.exists():
        print(f"{task}: nothing saved yet: the text is the original ({len(now)} characters)")
        hits = [m.group(0) for m in HISTORY.finditer(now)]
        print("history phrases in it:", hits or "none")
        return 0
    old_tpl, old_md = read(saved_tpl), read(saved_md)
    _, _, old = locate(old_tpl)
    if md.count(now) != 1:
        print(f"PROBLEM: the section does not hold the text of the template exactly once ({md.count(now)} times)")
        problems += 1
    if old_tpl.replace(old, now, 1) != tpl or old_md.replace(old, now, 1) != md:
        print("PROBLEM: something outside the evidence text differs from the saved originals")
        problems += 1
    print(f"{task}: {len(old)} -> {len(now)} characters ({len(now) - len(old):+d}); the first {len(os.path.commonprefix([old, now]))} characters are unchanged")
    old_numbers, new_numbers = numbers(old), numbers(now)
    added = sorted(set(new_numbers) - set(old_numbers))
    gone = sorted(set(old_numbers) - set(new_numbers))
    print("numbers in the new text that the old text does not hold:", added or "none")
    print("numbers of the old text that the new one lacks:", gone or "none")
    if added:
        problems += 1
    old_names, new_names = names(old), names(now)
    added_names = sorted(set(new_names) - set(old_names))
    gone_names = sorted(set(old_names) - set(new_names))
    print("names in backticks that the old text does not hold:", added_names or "none")
    print("names in backticks that the new text lacks:", gone_names or "none")
    if added_names:
        problems += 1
    hits = [m.group(0) for m in HISTORY.finditer(now)]
    print("history phrases left:", hits or "none")
    problems += bool(hits)
    old_artifacts = [m.group(0) for m in ARTIFACT.finditer(old)]
    artifacts = [m.group(0) for m in ARTIFACT.finditer(now) if m.group(0) not in old_artifacts or [x.group(0) for x in ARTIFACT.finditer(now)].count(m.group(0)) > old_artifacts.count(m.group(0))]
    print("clauses that end in a function word or two marks in a row (new ones):", sorted(set(artifacts)) or "none")
    problems += bool(artifacts)
    print("word diff (equal runs shortened; [-removed-] {+added+}):")
    print(word_diff(old, now))
    print(f"{task}: {'PROBLEMS: %d' % problems if problems else 'no mechanical problem'}")
    return 1 if problems else 0


def restore(task: str) -> int:
    for path in paths(task):
        saved = BACKUP / path.name
        if not saved.exists():
            die(f"no saved original of {path.name}")
        write(path, read(saved))
    print(f"{task}: originals put back")
    return 0


def main() -> int:
    argv = sys.argv[1:]
    if len(argv) < 2 or argv[0] not in {"show", "edit", "apply", "check", "restore"} or (argv[0] in {"edit", "apply"}) != (len(argv) == 3):
        print(__doc__)
        return 2
    task = argv[1]
    if not re.fullmatch(r"T\d\d", task):
        die("the task must look like T05")
    return {"show": lambda: show(task), "edit": lambda: edit(task, argv[2]), "apply": lambda: apply(task, argv[2]), "check": lambda: check(task), "restore": lambda: restore(task)}[argv[0]]()


if __name__ == "__main__":
    sys.exit(main())
