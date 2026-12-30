#!/usr/bin/env python3
"""F24: the example counts of the result records (examples_passing per task: the records of the contract's examples that
have a row of the same text and verdict in the rule data files as the task's section quotes them, counted by
work/fixd-F24/era_count.py) and the items of the records that held the old running tallies."""
import json
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")

EXAMPLES = {"T18": 4, "T19": 18, "T20": 39, "T21": 46, "T22": 56, "T23": 64, "T24": 64, "T25": 64, "T26": 64, "T27": 75,
            "T28": 75, "T29": 82, "T30": 93, "T31": 93, "T32": 98, "T33": 98, "T34": 111, "T35": 132, "T36": 164, "T37": 164}

# (task, key, index, old start, new text or None to delete)
ITEMS = [
    ("T18", "unverified", 1, "Four of the contract's 165 example sentences run;",
     "Four of the contract's example sentences run (the Pass of D1, its two Fail sentences and the Pass of the conclusions row) and none of its 9 battery rows; the others wait for the checks and entries that later tasks write."),
    ("T19", "unverified", 3, "Of the contract's 165 example sentences 18 run",
     "The 4 example sentences of Check 1 and 14 of D2 to D4 run, and 1 of the 9 battery rows (S7); 8 rows of D2 and 2 of D3/D8 wait for entries or the words check."),
    ("T20", "unverified", 0, "Only 39 of the contract's 165 example sentences run",
     "At this task only the 21 rows of claims_a.json are example sentences of the contract that run; the rest wait for entries that later tasks write."),
    ("T22", "notes_for_later_tasks", 1, "examples_passing 49 = 39 through T20",
     "examples_passing 56 = 46 through T21 + the 10 rows of binding.json. The recorded outputs of Step 2 ('48 deselected') and Step 4 ('58 passed' of tests/test_rules.py) include T21's rows and drift with them: re-record at the replay."),
    ("T27", "unverified", 0, "examples_passing 76 is the lead's figure", None),
    ("T30", "unverified", 3, "examples_passing 95 of 165 assumes", None),
    ("T31", "notes_for_later_tasks", 7, "The lead: the result file of T30 reports examples_passing 95",
     "examples_passing after T30 is 93: each of the contract's example records with a row of the same text and verdict in the rule data files as T30 quotes them (the figures 94 and 95 of the first records, and the later figures that followed them, did not add up)."),
    ("T32", "unverified", 0, "examples_passing 99 is the count after T31", None),
    ("T32", "notes_for_later_tasks", 1, "T36: the distinguishable-from rules",
     "T36: the distinguishable-from rules, cohort-quality and 'the release hit everyone' words are not read; the battery is at 6 of 9 after T32 (this task adds none)."),
    ("T36", "unverified", 10, "the contract's example export (ground/oracle-reuse/data/examples.json) still holds the D10 Pass 2 sentence",
     "the contract's example sentences, as the reference data holds them, still hold the D10 Pass and Fail sentences without ' at D1.', and a D13 Fail has no row of its own text: 'every example has a row of the same text and verdict' holds for all but three of the 164 until the contract change is applied (the owner questions, Q1, give what is known)"),
    ("T36", "notes_for_later_tasks", 6, "the plan's count of 165 example sentences against the 164 distinct records",
     "the plan counts 164 example sentences, the distinct records of the contract's tables, and the contract's line says 165: closed by owner question Q1, which gives the two sums; cell 176 is one of the 164 (row 14 of reasons.json) and is not the difference"),
]


def load(task):
    p = P2 / "status" / f"{task}.result.json"
    raw = p.read_text(encoding="utf-8")
    d = json.loads(raw)
    nl = "\n" if raw.endswith("\n") else ""
    assert json.dumps(d, indent=1, ensure_ascii=False) + nl == raw, task
    return p, d, nl


def main():
    touched = {}
    for task, value in EXAMPLES.items():
        p, d, nl = load(task)
        d["examples_passing"] = value
        touched[task] = (p, d, nl)
    for task, key, idx, start, new in ITEMS:
        p, d, nl = touched.get(task) or load(task)
        touched[task] = (p, d, nl)
        assert d[key][idx].startswith(start), (task, key, idx, d[key][idx][:80])
    # apply deletions from the highest index down so that the indexes stay those of the list above
    for task, key, idx, start, new in sorted(ITEMS, key=lambda r: (r[0], r[1], -r[2])):
        p, d, nl = touched[task]
        if new is None:
            del d[key][idx]
        else:
            d[key][idx] = new
    for task, (p, d, nl) in touched.items():
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + nl, encoding="utf-8")
    print("records written:", ", ".join(sorted(touched)))


main()
