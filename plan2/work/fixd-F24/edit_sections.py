#!/usr/bin/env python3
"""F24: prose edits of the sections and their templates (the same sentence in both; each old text stands once in each)."""
from pathlib import Path
import sys

S = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections")

EDITS = [
    ("T19",
     "Of the contract's 165 example sentences, 18 run (the 4 of Check 1 and the 14 of D2 to D4 that the case's ledger can hold) and one of its 9 battery rows (S7).",
     "The 4 example sentences of Check 1 and the 14 of D2 to D4 that the case's ledger can hold run, and so does one of the contract's 9 battery rows (S7)."),
    ("T20",
     "Of the contract's 165 example sentences, 39 now run: the 18 of the earlier tasks and the 21 rows of `claims_a.json`.",
     "The 21 rows of `claims_a.json` are example sentences of the contract that now run."),
    ("T21",
     "Of the contract's 165 example sentences, 46 now run: the 39 of the earlier tasks and the 7 rows of `claims_b.json`.",
     "The 7 rows of `claims_b.json` are example sentences of the contract that now run."),
    ("T27",
     "(4 that pass and 7 that fail), which brings the count that the rule files hold to 76 of 165, and two rows of the battery (a withheld cite and a spelled quantity) to the one that it already held, three of the nine.",
     "(4 that pass and 7 that fail) and two rows of the battery (a withheld cite and a spelled quantity) to the one that it already held, three of the nine."),
    ("T30",
     "(4 that pass and 7 that fail), which brings the count that the rule files hold to 94 of 165, and seven rows of the battery (T1, T3 and X1, and the rows C2, C3, C5 and C6 of the clauses of an action).",
     "(4 that pass and 7 that fail), three rows of the battery (T1, T3 and X1), which brings it to 6 of 9, and four rows of the clauses of an action (C2, C3, C5 and C6, rows of `frames.json` that are not contract rows)."),
    ("T30",
     "- The count of 95 of the contract's 165 example sentences was not recounted against the contract: it adds this task's 11 to the count that the earlier tasks give.\n",
     ""),
    ("T32",
     "(3 that pass and 2 that fail), which brings the count that the rule files hold to 99 of 165 and leaves the rows of the battery at the 6 of the 9 that it held.",
     "(3 that pass and 2 that fail) and leaves the rows of the battery at the 6 of the 9 that it held."),
    ("T34",
     "The rules file adds 7 of the contract's example sentences, which brings the count that the rule files hold to 106 of 165 and leaves the rows of the battery at the 6 of the 9 that it held.",
     "The rules file adds 7 rows, all example sentences of the contract (a row stands for every record of the contract that prints the same sentence with the same verdict under another rule), and leaves the rows of the battery at the 6 of the 9 that it held."),
    ("T35",
     "The rules file adds 21 of the contract's example sentences, which brings the count that the rule files hold to 127 of 165 and leaves the rows of the battery at the 6 of the 9 that it held.",
     "The rules file adds 21 of the contract's example sentences and leaves the rows of the battery at the 6 of the 9 that it held."),
    ("T36",
     "With the rules file, the example sentences of the contract that the rule files hold come to 164 (the 132 of the earlier tasks and the 32 of this one), and the rows of the battery to 9 of 9.",
     "The rules file completes the example sentences of the contract that the data files hold as rows (the limits below name the three that are not) and brings the rows of the battery to 9 of 9."),
    ("T36",
     "- The count of 164 example sentences comes from an export of the contract's examples with its five repeated sentences counted once. The contract's tables give 164 as well; its line that says 165 counts four repeats and not five.\n",
     "- The count of 164 example sentences comes from an export of the contract's examples with its five repeated sentences counted once. The contract's tables give 164 as well; its line that says 165 counts four repeats and not five (owner question Q1). All but three of the 164 are rows of the data files with the text and the verdict of the record, which is a match of text and verdict and not of the cites: the exceptions are the D10 Pass and Fail whose rows end `at D1.` and a D13 Fail with the installs clause, which tests written in code try.\n"),
]

def main(apply: bool) -> int:
    bad = 0
    for task, old, new in EDITS:
        for name in (f"{task}.md", f"{task}.tpl.md"):
            p = S / name
            text = p.read_text(encoding="utf-8")
            n = text.count(old)
            if n != 1:
                print(f"{name}: the old text stands {n} times: {old[:70]!r}")
                bad += 1
                continue
            if apply:
                p.write_text(text.replace(old, new), encoding="utf-8")
    return bad

if __name__ == "__main__":
    bad = main(False)
    if bad:
        sys.exit(1)
    main(True)
    print("applied", len(EDITS), "edits to the sections and their templates")
