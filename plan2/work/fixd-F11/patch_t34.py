"""Patch T34.md and T34.tpl.md by hand-written replacements (run with python3 -I)."""
import re
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
SB = f"{P}/sandbox2"

ROW = (
    "| `test_a_segment_that_the_breakdown_spells_in_other_letters_fails_rows_complete` (4 rows) | The case's retention table with its platform segment rewritten, checked against the case's breakdown: iOS written Web (a segment that the breakdown lacks) passes; iOS written ios fails with `retention platform=ios and breakdown platform=iOS differ only in letter case`; android and ios both lowercased are 2 faults (`2 missing or duplicate rows; first: retention platform=android and breakdown platform=Android differ only in letter case`); the column written Platform fails with `retention column Platform and breakdown column platform differ only in letter case`. "
    "| A retention table that spells a segment or a column in other letters than the breakdown, which is joined to it by the exact spelling and loses the installs of the segment with no check failed and no word on the cause, a fault that names only one of the two spellings, or a segment that the breakdown merely lacks failed as a spelling. |\n"
)
AFTER_ROW = "| `test_a_blank_an_absent_a_repeated_cell_or_a_changing_cohort_size_fails_rows_complete` (1 row) |"

EDITS = [
    ("`tests/test_retention_pipeline.py` holds 30 tests of 57 rows", "`tests/test_retention_pipeline.py` holds 31 tests of 61 rows"),
    (
        "The 6 that pass are those that expect nothing: four blocker rows that are right to find no blocker, the additive `partial_window`, and the row of a ledger over its limit that a long brief fills, which names no table, as it did not before.",
        "The 7 that pass are those that expect nothing: four blocker rows that are right to find no blocker, the additive `partial_window`, the row of a ledger over its limit that a long brief fills, which names no table, as it did not before, and the row of a retention segment that the breakdown merely lacks, which a check that does not read the table passes as it should.",
    ),
    (
        "and a row that a cohort lacks is named by `parts_sum_to_total` as a row that is not there.\n",
        "and a row that a cohort lacks is named by `parts_sum_to_total` as a row that is not there. When a breakdown and a retention table are both given, `rows_complete` also fails a retention column or segment value that the breakdown spells in other letters (`ios` for `iOS`, `Platform` for `platform`) and names both spellings: the two tables are joined by the exact spelling, so such a segment meets no row of the breakdown, the installs of its row were lost with no check failed, and the run ended in `new_players_not_read` or `cannot_say` for a cause that no line named. Each such spelling counts as one of the missing or duplicate rows, and a retention segment that the breakdown does not hold in any letters is no fault.\n",
    ),
    (
        "to what is printed (the tables, the caption, the sections, the flag), to the cause that a refused retention headline names",
        "to what is printed (the tables, the caption, the sections, the flag), to the check of the spellings that the table and the breakdown share (a value or a column in other letters not looked for, a spelling that is the same counted as a fault, a value that the breakdown lacks counted as a fault, the letters compared with their case, the faults in reverse order), to the cause that a refused retention headline names",
    ),
    (
        "Three things were cut: the mix-effect line of the command test,",
        "Four things were cut: the mix-effect line of the command test,",
    ),
    (
        "(the Retention line stays, because the report test reads only the beginning of its section); and the branch of `quality.py`",
        "(the Retention line stays, because the report test reads only the beginning of its section); the row of the spelling test for a segment that is spelled as the breakdown spells it, which every case run of the pipeline passes through `rows_complete` already (the change that fails such a segment is refused by 20 other tests of the pipeline); and the branch of `quality.py`",
    ),
    (
        "- The changes of Step 5 are hand-made and not exhaustive.",
        "- `rows_complete` looks for one difference between the two tables' spellings, the letter case (compared with `str.casefold`); a segment that is spelled otherwise (`i-OS`, a trailing word) meets no row of the breakdown and is not reported, and neither is a retention segment that the breakdown lacks in any letters. A failed `rows_complete` withholds every figure of the run, so a segment written `ios` in the retention file and `iOS` in the breakdown stops the report from printing figures until one file is changed to agree with the other; that the spelling is a failed check and not a note on the run is the plan's choice, not the contract's.\n- The changes of Step 5 are hand-made and not exhaustive.",
    ),
]
MD_ONLY = [
    ("The writers made **72 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. 67 were refused by at least one test and 5 were refused by no test;",
     "The writers made **79 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. 74 were refused by at least one test and 5 were refused by no test;"),
]


def apply(text, edits):
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    return text


def insert_row(text):
    i = text.index(AFTER_ROW)
    j = text.index("\n", i) + 1
    return text[:j] + ROW + text[j:]


BLOCK = re.compile(r"(<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n)(?P<body>.*?)\n(?P=fence)\n", re.S)


def requote(text, paths):
    seen = []

    def sub(m):
        if m.group("path") not in paths:
            return m.group(0)
        seen.append(m.group("path"))
        body = open(f"{SB}/{m.group('path')}", encoding="utf-8").read()
        assert body.endswith("\n") and not body.endswith("\n\n")
        return m.group(1) + body + m.group("fence") + "\n"

    out = BLOCK.sub(sub, text)
    assert sorted(seen) == sorted(paths), seen
    return out


md = open(f"{P}/sections/T34.md", encoding="utf-8").read()
md = requote(md, ["analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py", "analyst-iv-diagnose/tests/test_retention_pipeline.py"])
md = apply(md, EDITS + MD_ONLY)
md = insert_row(md)
open(f"{P}/sections/T34.md", "w", encoding="utf-8").write(md)

tpl = open(f"{P}/sections/T34.tpl.md", encoding="utf-8").read()
tpl = apply(tpl, EDITS)
tpl = insert_row(tpl)
open(f"{P}/sections/T34.tpl.md", "w", encoding="utf-8").write(tpl)
print("patched")
