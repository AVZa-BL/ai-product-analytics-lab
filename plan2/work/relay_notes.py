"""Relay the notes of finished build tasks to the later tasks they name (slice 2 build).

The writers of a layer are not shown what the writers of earlier layers reported. A note that names a
later task ("T11 (ratio and funnel): replace the stopgap ...") is therefore appended to the writer_notes
of that task in final.json, which each writer reads when it starts. Only tasks that have not started
(no status/<id>.log) receive notes: a running writer has already read its entry.

usage: python3 relay_notes.py [--write]        (without --write: print the routing only)

Idempotent: a note whose exact text is already in the writer_notes of the target is left alone.
Writes final.json atomically in its exact form (json.dumps(indent=1, ensure_ascii=False), no final newline).
"""

import json
import os
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
STATUS = P2 / "status"
MARK = "Notes of finished tasks, relayed by the lead"
HEAD = (
    f"\n\n{MARK} (the code in the sandbox is the truth: where a note and the code differ, follow the code "
    "and say so in your deviations): "
)
ID = re.compile(r"\bT(\d{2})\b")
# Notes that name a later task only by its job, routed by hand: (source, kind, number) -> target tasks.
# T08 note 5: movement_table must grow the change_pp column of a rate movement (T12) and the age key (T34).
# T09 note 2: DiagnoseResult.status (T10 creates it); note 7: report._default and the types of RangeView / EventGate (T24 re-quotes
# report.py, T28 adds EventGate fields); note 8: the planted() helpers of the hostile-text test (T24 adds the model sections).
EXTRA_ROUTES = {
    ("T08", "note", 5): ["T12", "T34"],
    ("T09", "note", 2): ["T10"],
    ("T09", "note", 7): ["T24", "T28"],
    ("T09", "note", 8): ["T24"],
    ("T13", "note", 1): ["T14"],
    ("T13", "note", 2): ["T14", "T26", "T27"],
    ("T13", "note", 3): ["T14", "T26", "T27"],
    ("T13", "note", 4): ["T14"],
    ("T13", "note", 5): ["T14", "T27"],
    ("T16", "contract", 1): ["T19", "T20", "T22", "T23"],
    ("T16", "contract", 2): ["T22", "T33", "T34"],
    ("T16", "contract", 3): ["T22", "T27", "T34"],
    ("T16", "contract", 4): ["T23", "T25"],
    ("T16", "note", 2): ["T18", "T23", "T25"],
    ("T16", "note", 3): ["T25", "T28"],
    ("T16", "note", 4): ["T25"],
    ("T16", "note", 6): ["T25", "T29", "T30", "T36"],
    ("T16", "note", 7): ["T28", "T29"],
    ("T16", "note", 8): ["T25"],
    ("T17", "contract", 1): ["T25", "T34"],
    ("T17", "contract", 2): ["T18", "T23", "T25"],
    ("T17", "contract", 3): ["T18", "T27", "T28"],
    ("T17", "contract", 4): ["T20", "T21"],
    ("T17", "contract", 5): ["T18", "T25", "T27", "T34"],
    ("T17", "note", 3): ["T18", "T22", "T23", "T35"],
    ("T17", "note", 1): ["T18"],
    ("T17", "note", 4): ["T18", "T25"],
    ("T17", "note", 6): ["T20", "T21"],
    ("T17", "note", 7): ["T24", "T27"],
}
POINTER_MARK = "What the finished tasks before you tell you:"
POINTER = (
    f"\n\n{POINTER_MARK} the build script does not show you the reports of earlier writers. Before you write "
    "a test, run  python3 {P2}/work/notes_of.py --for {ID}  : it prints, for every finished task that this task "
    "depends on (directly or through others), the files it created, the contract changes it made and the notes "
    "it left for later tasks (fixtures and helpers of its tests, refusal words, stopgaps that a later task "
    "replaces, what a stub comment got wrong). The code in the sandbox is the truth: where a note and the code "
    "differ, follow the code and say so in your deviations. Nothing from that output goes into the plan as a "
    "scratch path."
)
FORM_MARK = "Form rule from the lead (a defect of finished sections, now checked by check_sections.py as PROCESS):"
FORM = (
    f"\n\n{FORM_MARK} the finished plan is read by people who have only the repository, the committed design and "
    "contract, and the plan, so its prose never tells how the plan was produced. Never write 'the writer of this "
    "section', 'by the writer', 'the sandbox', 'the stub' or 'the stub's comment', 'the notes this plan was built "
    "from', 'the task entry', 'the oracle', 'the lead', 'final.json'. Never write that you did not run the whole "
    "suite or the replay of the plan: Step 4 runs the whole suite and whoever executes the plan replays all of it. "
    "The Limits say only what is unverified about the project (an input, a platform, a behaviour no test pins, a "
    "value not compared with its published source: say 'was not compared with <the source>' and nothing about why). "
    "A number or a table that comes from the committed design or contract is said to come from there ('the design's "
    "reference vectors'), not from 'the notes'."
)

CITE_MARK = "Citation rule from the lead (a defect of a finished section, now checked by check_sections.py as CITE):"
CITE = (
    f"\n\n{CITE_MARK} 'contract N.M' and 'design N' in the plan's prose mean the sections of the committed files under "
    "docs/design/, by the numbers printed in their headings (contract 3.5 is Withholding, 9.5 Blockers, 10 Printed by code). "
    "CONTRACT.md of the planning is not in the repository and its numbers differ from the committed ones from section 3 on "
    "(its 3.6 is Withholding, the committed 3.6 is Limits), so never cite it by number, whether you write 'contract' or "
    "'section'. Cite a committed section only when it says what you cite it for. A fact that only CONTRACT.md gives (a late "
    "import and the task that adds it, what a creator writes, a default of its section 12) is cited as the task ('T24 adds "
    "the import') or said in words, never by a number."
)

STEP5_MARK = "Evidence rule from the lead (Step 5 of a finished section ran to four paragraphs of history, now caught by check_sections.py as PROCESS):"
STEP5 = (
    f"\n\n{STEP5_MARK} Step 5 holds, in this order: the line @@MUTATIONS@@; one paragraph (about 150 words at most) that names the "
    "kinds of change you tried (which rules, boundaries and lists); and, only if you cut a test or a file as redundant or left a change "
    "unrefused, one short paragraph with the evidence (what was cut and which change is still refused, or why the unrefused change cannot "
    "be shown). It never tells how the list of changes was made or grew: no 'run first against', 'as first written', 'the list was run "
    "again', 'had been named', 'the files as they stood before', no description of a fixture that was changed after a run; the finished "
    "tests are what the plan shows. What stays unverified goes to Limits."
)


def targets(text: str, source: str, known: set[str], started: set[str]) -> list[str]:
    ids = {f"T{m}" for m in ID.findall(text)}
    return sorted(i for i in ids if i in known and i != source and i not in started)


def main() -> None:
    write = "--write" in sys.argv[1:]
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    by_id = {t["id"]: t for t in data["tasks"]}
    known = set(by_id)
    started = {p.name.split(".")[0] for p in STATUS.glob("T*.log")}
    sources = sorted(p.name.split(".")[0] for p in STATUS.glob("T*.result.json"))

    pending: dict[str, list[str]] = {}
    unrouted: list[str] = []
    for src in sources:
        result = json.loads((STATUS / f"{src}.result.json").read_text(encoding="utf-8"))
        items = [("note", i, n) for i, n in enumerate(result.get("notes_for_later_tasks") or [], 1)]
        items += [
            ("contract change", i, json.dumps(c, ensure_ascii=False) if not isinstance(c, str) else c)
            for i, c in enumerate(result.get("contract_changes") or [], 1)
        ]
        for kind, i, text in items:
            where = targets(text, src, known, started)
            extra = EXTRA_ROUTES.get((src, kind.split()[0], i), [])
            where = sorted(set(where) | {t for t in extra if t in known and t not in started})
            label = f"(from {src}, {kind} {i}) {text}"
            if not where:
                unrouted.append(f"{src} {kind} {i}: {' '.join(text.split())[:110]}")
                continue
            for t in where:
                if text not in by_id[t]["writer_notes"]:
                    pending.setdefault(t, []).append(label)

    for t in sorted(pending):
        print(f"{t}: {len(pending[t])} new item(s)")
        for label in pending[t]:
            print("   " + " ".join(label.split())[:150])
    print(f"unrouted (no later task that has not started is named): {len(unrouted)}")
    for u in unrouted:
        print("   " + u)
    print(f"started tasks: {len(started)}; finished: {len(sources)}")
    if not write:
        return
    for t in sorted(known - started):
        if POINTER_MARK not in by_id[t]["writer_notes"]:
            by_id[t]["writer_notes"] = by_id[t]["writer_notes"].rstrip() + POINTER.format(P2=P2, ID=t)
    for t in sorted(known - started):
        if FORM_MARK not in by_id[t]["writer_notes"]:
            by_id[t]["writer_notes"] = by_id[t]["writer_notes"].rstrip() + FORM
    for t in sorted(known - started):
        if CITE_MARK not in by_id[t]["writer_notes"]:
            by_id[t]["writer_notes"] = by_id[t]["writer_notes"].rstrip() + CITE
    for t in sorted(known - started):
        if STEP5_MARK not in by_id[t]["writer_notes"]:
            by_id[t]["writer_notes"] = by_id[t]["writer_notes"].rstrip() + STEP5
    for t, labels in pending.items():
        notes = by_id[t]["writer_notes"].rstrip()
        if MARK in notes:
            notes += " " + " ".join(f"{i}" for i in labels)
        else:
            notes += HEAD + " ".join(f"[{n}] {x}" for n, x in enumerate(labels, 1))
        by_id[t]["writer_notes"] = notes
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print(f"written: {len(pending)} task(s) with relayed notes; pointer in {len(known - started)} task(s)")


if __name__ == "__main__":
    main()
