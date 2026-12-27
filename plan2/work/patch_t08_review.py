"""Review fixes to the prose of T08 and T07 (idempotent, with backups): claims that the test files or the records did not support.

economy-2   T08 Guards row of the test of the rows beyond the top: the residual is `n/a` there (no (total) row), not withheld.
economy-3   T08 Step 5: the changes leave out three of the ten marks and change two of the three block markers; the other seven marks
            and the heading marker were tried one at a time afterwards (work/spotcheck_t08_marks.py: 8 of 8 refused by a test).
economy-10  T08 Why: one row holds all the marks; the escaping is slice 1's except the two definitions the header lists as adapted.
economy-11  T08 Guards row of the hidden-character test: a range lost in a copy (an end mistyped is seen only when it excludes the
            character that a row pins; the Limits already say so).
forms-5     T08 Limits: the Mapping block prints three windows, the contract lists two: a default, with its reason.
withholding-6  T07 Limits: the section references of the committed clearing input of `relations_not_computed` are left out.

The sections and their templates carry the same prose, so each replacement is made in both (exactly once each). Idempotent.
"""

import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SEC = P2 / "sections"
BACKUP = P2 / "work" / "patches" / "review-t08-batch2"

T08 = [
    (
        "and so are the residual and the counts under the table.",
        "and so are the counts under the table (the residual reads `n/a` there: the twelve platforms have no `(total)` row).",
    ),
    (
        "(each mark left out of the set, an underscore escaped everywhere or never, the markers of a block, a sign before a digit, each category",
        "(the pipe, the tilde and the backslash left out of the set, an underscore escaped everywhere or never, the number marker of a block "
        "left out or its backslash put before the number, a sign before a digit, each category",
    ),
    (
        "every change to the escape of a name or a reason that a file can write is refused.\n",
        "every change to the escape of a name or a reason that a file can write is refused. Eight more changes were made after the list above, "
        "each on its own on a copy as the others were: each of the seven marks that none of the changes above leaves out (the backtick, the "
        "asterisk, the two square brackets, the two angle brackets and the ampersand) and the heading marker of a block was left out of its "
        "set, and a test refused each of the eight; they are not in the count.\n",
    ),
    (
        "The escaping that every text of a file or a model goes through (`escape_prose` and `code_span`) is slice 1's. The risk is high:",
        "The escaping that every text of a file or a model goes through (`escape_prose` and `code_span`) is slice 1's, except the two "
        "definitions that the header of the file lists as adapted: `_controls`, which reads a table of its own of the characters that draw "
        "as blanks, and `_code`, which is `code_span` here. The risk is high:",
    ),
    (
        "and a row for each mark and each kind of hidden character (contract 3.5, 9.5 and 10).",
        "and one row for all the marks and a row for each kind of hidden character (contract 3.5, 9.5 and 10).",
    ),
    (
        "a range of the table that is lost or mistyped in a copy;",
        "a range of the table that is lost in a copy;",
    ),
    (
        "with a full stop added after a text that has none so that the line reads as two sentences.\n",
        "with a full stop added after a text that has none so that the line reads as two sentences; and the Mapping block prints the "
        "window before the base beside the current window and the base, because the base pair of the ledger compares the base with it "
        "(contract 4.1), where the contract lists the block as the two windows.\n",
    ),
]
T07 = [
    (
        "the blocker of a check that could not run clears with the input in that check's own entry;",
        "the blocker of a check that could not run clears with the input in that check's own entry; the section references that the "
        "committed table of blockers adds to a clearing input (`(4.3, 4.9)` after the input of `relations_not_computed`) are left out of the "
        "printed input, since a section number means nothing in a report;",
    ),
]

FILES = {
    "T08.md": (SEC / "T08.md", T08),
    "T08.tpl.md": (SEC / "T08.tpl.md", T08),
    "T07.md": (SEC / "T07.md", T07),
    "T07.tpl.md": (SEC / "T07.tpl.md", T07),
}


def apply(text: str, edits: list[tuple[str, str]], where: str) -> str:
    for old, new in edits:
        if text.count(old) == 1:
            text = text.replace(old, new)
        elif text.count(old) == 0 and text.count(new) == 1:
            continue  # applied before
        else:
            raise SystemExit(f"{where}: the text to change is found {text.count(old)} time(s):\n{old}")
    return text


def main() -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    new = {}
    for key, (path, edits) in FILES.items():
        target = BACKUP / key
        if not target.exists():
            shutil.copyfile(path, target)
        new[key] = apply(path.read_text(encoding="utf-8"), edits, key)
    for key, text in new.items():
        path = FILES[key][0]
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print("patched:", ", ".join(new))


if __name__ == "__main__":
    sys.exit(main())
