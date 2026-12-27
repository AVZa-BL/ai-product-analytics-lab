"""The Step 5 record of T05 after the lifecycle rule (idempotent, with backups).

A failed `partial_window` also withholds the lifecycle, so the row of that check differs from the nine entry families and the
change of `_check` that gives every failed check the nine is refused (by the tests of the partial window); a change that
leaves the lifecycle out of that row was added. The catalogue (work/T05/mutate.py) has 174 changes, 170 refused and 4 not
(work/T05/mutations.json, run on a copy of the project as it was when the task finished, with the lifecycle edit);
the numbers of the prose are those of work/T05/mutate.detail.json (170 of 174 refused, 112 by one test only).
The first paragraph of the record is the one that tools/embed.py makes from mutations.json.
"""

import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SEC = P2 / "sections"
BACKUP = P2 / "work" / "patches" / "lifecycle-partial"
os.environ.setdefault("PLAN_WORK", str(P2 / "work"))
sys.path.insert(0, str(P2 / "tools"))
import embed  # noqa: E402  (tools/embed.py: the paragraph is made, not typed)

PROSE = [
    (
        "The five that no test refused are listed with their reasons. Three are lines",
        "The four that no test refused are listed with their reasons. Three are lines",
    ),
    (
        " One is the line of `_check` that gives a failed check the nine families instead of the families of its row: every check "
        "that this task can fail has the nine in its row, and the one whose row differs (`players_tie_out`, with `lifecycle`) cannot "
        "fail until the task that reads the players file. The last takes the first of two total rows",
        " The last takes the first of two total rows",
    ),
    (
        "155 were refused, and the five that were not are the five above.",
        "155 were refused, and the five that were not were the four above and the line of `_check` that gives a failed check the nine "
        "families instead of the families of its row, which is refused since a failed partial window also withholds `lifecycle`, so "
        "that the nine are no longer the row of every check that can fail.",
    ),
    ("Thirteen changes were added:", "Fourteen changes were added:"),
    (
        "two boundaries of `partial_window` and the two lengths that a basis does not agree with.",
        "two boundaries of `partial_window`, the two lengths that a basis does not agree with and the lifecycle left out of what a "
        "failed partial window withholds.",
    ),
    ("refuse 168 of the 173 changes", "refuse 170 of the 174 changes"),
    ("111 changes are refused by one test only.", "112 changes are refused by one test only."),
]
OLD_HEAD = (
    "The writers made **173 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, "
    "with the task's tests run against it and the change undone. 168 were refused by at least one test and 5 were refused by no test; "
    "the 5 are listed with the reason given for it under *Mutation evidence*."
)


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
    new_head = embed.do_mutations(SEC / "T05.tpl.md")
    md_path, tpl_path = SEC / "T05.md", SEC / "T05.tpl.md"
    for path in (md_path, tpl_path):
        target = BACKUP / f"T05.step5.{path.name}"
        if not target.exists():
            shutil.copyfile(path, target)
    md = apply(md_path.read_text(encoding="utf-8"), PROSE + [(OLD_HEAD, new_head)], "T05.md")
    tpl = apply(tpl_path.read_text(encoding="utf-8"), PROSE, "T05.tpl.md")
    for path, text in ((md_path, md), (tpl_path, tpl)):
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print("T05.md and T05.tpl.md: the Step 5 record patched")


if __name__ == "__main__":
    sys.exit(main())
