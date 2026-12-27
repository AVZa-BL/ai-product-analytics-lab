"""Review fix to T05, T07 and T11 (idempotent, with backups): a failed `partial_window` also withholds the `W1` lifecycle entries.

The committed contract says that a failure of the partial window withholds "the W1 entries" (the row of the table of checks) and
defines W1 for the lifecycle as the transition from the base window to the current one, which ends on the last day of the current
window; the fixture row that lists eight families is a 7-day case, which has no lifecycle. So `WITHHOLDS["partial_window"]` holds
the nine entry families and `lifecycle`; `rows_complete` and `parts_sum_to_total` stay as they are (the players file is not their
table). One edit of the sandbox: quality.py, tests/test_quality.py and tests/test_computed_table.py; the quoted blocks and the prose
of sections/T05.md, T07.md and T11.md (and the prose of the two templates) follow. Every replacement applies exactly once (or, when
the text is already new, zero times and the new text exactly once).

usage: python3 patch_lifecycle_partial.py [--sandbox-only | --sections-only]
"""

import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SB = P2 / "sandbox" / "analyst-iv-diagnose"
SEC = P2 / "sections"
BACKUP = P2 / "work" / "patches" / "lifecycle-partial"

QUALITY = [
    (
        '    "partial_window": Withhold(\n        windows="W1", families=_ENTRY_FAMILIES, action="rerun_when_complete"\n    ),\n',
        "    # a partial last day also holds back the transition of the players, which ends on that day\n"
        '    "partial_window": Withhold(\n'
        '        windows="W1", families=(*_ENTRY_FAMILIES, "lifecycle"), action="rerun_when_complete"\n    ),\n',
    ),
]
TEST_QUALITY = [
    (
        '    "contrast",\n)\nTHE_TABLES = "the tables"\n',
        '    "contrast",\n)\nPARTIAL_FAMILY = (*EVERY_FAMILY, "lifecycle")  # what a failed partial window withholds\n'
        'THE_TABLES = "the tables"\n',
    ),
    (
        "def consequence(state, needs, action):\n",
        "def consequence(state, needs, action, families=EVERY_FAMILY):\n",
    ),
    (
        '        "failed": (EVERY_FAMILY, action, needs),\n',
        '        "failed": (families, action, needs),\n',
    ),
    (
        '    assert (check.withholds, check.action, check.needs) == consequence(\n'
        '        state, A_DATA_THROUGH, "rerun_when_complete"\n    )\n',
        '    assert (check.withholds, check.action, check.needs) == consequence(\n'
        '        state, A_DATA_THROUGH, "rerun_when_complete", PARTIAL_FAMILY\n    )\n',
    ),
    (
        '    ("partial_window", "partial window", "W1", EVERY_FAMILY, "rerun_when_complete"),\n',
        '    ("partial_window", "partial window", "W1", PARTIAL_FAMILY, "rerun_when_complete"),\n',
    ),
]
TEST_COMPUTED = [
    (
        'THE_CURRENT_PAIR = {pair for pair in EVERYTHING if pair[1] != "W0"}\n',
        'THE_CURRENT_PAIR = {pair for pair in EVERYTHING if pair[1] != "W0"} | {("lifecycle", "W1")}\n',
    ),
]

# prose of the plan (the same words in the section and its template)
T05_PROSE = [
    (
        "the families (the nine entry families, none, or `lifecycle` for the players tie-out)",
        "the families (the nine entry families, the nine and `lifecycle` for the partial window, none, or `lifecycle` for the players tie-out)",
    ),
]
T07_PROSE = [
    (
        "a failed `partial_window` withholds the current pair only (its contrast too, which has no window), ",
        "a failed `partial_window` withholds the current pair only (its contrast too, which has no window, and the lifecycle of the current pair, "
        "which ends on the same last day), ",
    ),
]

FILES = {
    "quality.py": SB / "src/analyst_iv_diagnose/quality.py",
    "test_quality.py": SB / "tests/test_quality.py",
    "test_computed_table.py": SB / "tests/test_computed_table.py",
    "T05.md": SEC / "T05.md",
    "T05.tpl.md": SEC / "T05.tpl.md",
    "T07.md": SEC / "T07.md",
    "T07.tpl.md": SEC / "T07.tpl.md",
    "T11.md": SEC / "T11.md",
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
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    BACKUP.mkdir(parents=True, exist_ok=True)
    for key, path in FILES.items():
        target = BACKUP / key
        if not target.exists():
            shutil.copyfile(path, target)
    new = {}
    if mode != "--sections-only":
        new["quality.py"] = apply(FILES["quality.py"].read_text(encoding="utf-8"), QUALITY, "quality.py")
        new["test_quality.py"] = apply(FILES["test_quality.py"].read_text(encoding="utf-8"), TEST_QUALITY, "test_quality.py")
        new["test_computed_table.py"] = apply(
            FILES["test_computed_table.py"].read_text(encoding="utf-8"), TEST_COMPUTED, "test_computed_table.py"
        )
    if mode != "--sandbox-only":
        new["T05.md"] = apply(
            FILES["T05.md"].read_text(encoding="utf-8"), QUALITY + TEST_QUALITY + T05_PROSE, "T05.md"
        )
        new["T05.tpl.md"] = apply(FILES["T05.tpl.md"].read_text(encoding="utf-8"), T05_PROSE, "T05.tpl.md")
        new["T07.md"] = apply(FILES["T07.md"].read_text(encoding="utf-8"), TEST_COMPUTED + T07_PROSE, "T07.md")
        new["T07.tpl.md"] = apply(FILES["T07.tpl.md"].read_text(encoding="utf-8"), T07_PROSE, "T07.tpl.md")
        new["T11.md"] = apply(FILES["T11.md"].read_text(encoding="utf-8"), QUALITY, "T11.md")
    for key, text in new.items():
        path = FILES[key]
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print("patched:", ", ".join(new))


if __name__ == "__main__":
    sys.exit(main())
