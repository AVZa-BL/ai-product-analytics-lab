#!/usr/bin/env python3
"""Build the args of wf-critique.js from final.json.

    python3 make_critique_args.py FINAL.json > critique-args.json

taskRanges: three groups of consecutive tasks (document order) of about equal estimated size (source plus test lines);
the manual task always belongs to the last group. Each group is one sentence that names the task sections to read.
ownerDecisions: the recorded assumptions of final.json (user_decisions), one line each, so that critics do not
re-open a question the owner has not been asked yet and do not report the assumption as a defect.
knownFindings: the findings of the early review of T07 and T08 (work/review-t08/result.json) that the fixes made before the critique
did not settle (CARRIED below), and the findings of the revision of T12 that the revision left (LATER below); the critique's triage settles
each of them with the findings of its own lenses.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

EARLY = Path(__file__).resolve().parent / "review-t08" / "result.json"
# finding id of the early review -> where it points (the line numbers it quotes have moved since: the names of tests and functions stay)
CARRIED = {
    "economy-1": "T08 tests/test_tables.py: the prose-escaping test",
    "economy-6": "T08 tests/test_tables.py: the withheld-cell test",
    "economy-7": "T08 tests/test_tables.py: the not-shown test",
    "economy-8": "T08 tests/test_tables.py: the code-span test",
    "economy-9": "T08 tests/test_tables.py and tables.py: a row beyond the top",
    "forms-4": "T08 tests/test_tables.py: the failed-check helper; T05 quality.py",
    "withholding-3": "T07 gates.py and computed_table.py; T08 tables.py: the crossed split",
    "ledger-3": "T07 computed_table.py: the label of an entry",
}


# Findings of the independent checks of the revision of T12 (work/revise-t12/result.json, work/after_verify.md of 2026-12-04) that the revision did not fix.
# Each is a finding in the shape of a lens finding; the lens name says where it comes from.
SCRATCH = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/revise-t12/verify"
LATER = [
    {
        "id": "REVISION-T12-V1",
        "lens": "revision-t12",
        "severity": "minor",
        "area": "T07 computed_table.py `_split` and T08 tables.py `_split_block` (additive); T12 computed_table.py `_ratio_split` and tables.py `_ratio_block` (ratio): a value named (other)",
        "claim": (
            "A dimension with more than top_segments (10) values folds the rest under `<dim>=(other)`; a value of the data that is literally named `(other)` "
            "shares that location. The ledger then holds two sets of split entries at one location (25 entries at one location in a probe), the printed table "
            "treats the name as already shown and drops the real value's row (12 values, 11 rows, and the line still says values beyond the top: 2), the report "
            "is built from the same table, and nothing refuses or warns. The additive split has the same flaw (T07/T08); for a ratio dimension the era table "
            "printed every row, so it is a small regression there."
        ),
        "evidence": (
            "Independent code verifier of the T12 revision: tables.py `_ratio_block` does `shown.pop(f\"{dim}=(other)\", None)` and computed_table.ratio_cells skips "
            "`row.seg in shown`; `_ratio_split` writes the fold under the literal seg `<dim>=(other)`. `(other)` and `(not set)` are the labels of a Google "
            "Analytics export, so the input is plausible. The committed contract is silent on a real value with that name. The section of T12 lists it as not tried."
        ),
        "reproducer": f"{SCRATCH}/py.sh {SCRATCH}/repro_other2.py (a ratio breakdown with platforms t01..t11 and one named (other))",
        "proposed_fix": (
            "Decide in ONE place for both kinds: refuse the name at the reader (a Question or an InputError that names the file and the value), or give the fold a "
            "name that no value can have; or take the rows beyond the top from the typed rows whenever cuts > 0 instead of removing a row by name. A test for the name."
        ),
        "needs_owner": False,
        "confidence": "reproduced",
    },
    {
        "id": "REVISION-T12-perf",
        "lens": "revision-t12",
        "severity": "minor",
        "area": "T11 decompose.py `_ratio_split` (used by T12): time grows with the square of the number of values of a ratio dimension",
        "claim": "`_ratio_split` takes 0.6 s at 2,000 values of one ratio dimension, 2.6 s at 4,000 and 10.4 s at 8,000 (printed tables and the other steps are linear); a dimension with that many values is possible in a log export.",
        "evidence": "Timed by the independent code verifier of the T12 revision (300 and 3,000 values were also run for correctness). The section of T12 names it under Limits as not tried; no test or limit holds it.",
        "reproducer": "",
        "proposed_fix": "Find the quadratic step (a per-segment pass over all segments) and make it one pass, or state the largest dimension that is tried and refuse a larger one with a question; either way say it under Limits.",
        "needs_owner": False,
        "confidence": "measured",
    },
    {
        "id": "REVISION-T12-V2",
        "lens": "revision-t12",
        "severity": "nit",
        "area": "T08 tables.py `_typed_cells` and T12 tables.py `_ratio_block`: an undefined statistic under a failed check",
        "claim": (
            "Under a failed check, a statistic that is undefined (denominator change % of a segment with no base users) prints `n/a` for a row that has its own "
            "entries, and `withheld (check failed: partial window)` for a row beyond the top. Both mean no figure; the words differ with the row's position. The additive twin is the same."
        ),
        "evidence": "tables.py `_ratio_block`: `_show(cells.get(stat), held)` for the top rows against `_withheld(held) if held else cells.get(stat, \"n/a\")` for rows beyond the top.",
        "reproducer": f"{SCRATCH}/py.sh {SCRATCH}/nit_na.py",
        "proposed_fix": "Print the same word for the same state in both places, or say in Limits that the words differ.",
        "needs_owner": False,
        "confidence": "reproduced",
    },
    {
        "id": "REVISION-T12-V3",
        "lens": "revision-t12",
        "severity": "nit",
        "area": "T11 decompose.py `_ratio_split` and T12 computed_table.py `_ratio_other`: the one-window rule is written twice",
        "claim": "`r0 = a0/b0 if b0 else a1/b1; r1 = a1/b1 if b1 else r0` is in both places; a change of the contract's one-window rule would have to be made twice, and only the FOLDS cases NEW and LOST would notice a copy that was left.",
        "evidence": "Read side by side by the independent code verifier, who also showed that a change of the copy in `_ratio_other` alone is killed by those cases (so it is guarded); the verifier would leave it as it is.",
        "reproducer": "",
        "proposed_fix": "One function that both call, or leave it and say so.",
        "needs_owner": False,
        "confidence": "read, guarded by tests",
    },
    {
        "id": "REVISION-T14-D1",
        "lens": "revision-t14",
        "severity": "minor",
        "area": "T11 decompose.py `_daily_rates` and T14 rank.py `series_range`: a day of a ratio or funnel table whose denominator is 0",
        "claim": (
            "A day whose denominator is 0 has no rate, so `Analysis.daily` and `Analysis.denominators` leave it out and every window that holds it is not whole: "
            "a pair of windows with such a day has no range (nothing is printed for it, no blocker says why) and the history of a series stops at the first window that has one. "
            "Contract 4.1 gives a ratio window as the sum of the numerators over the sum of the denominators, which would keep the day (it adds nothing to the denominators), "
            "and the movement's own change does keep it, so the range and the movement agree everywhere except in a window with such a day, where the range is missing. "
            "For a small game a day with no installs is plausible, and one such day in the current window removes the whole range table."
        ),
        "evidence": (
            "Read by the lead and by the independent code verifier and the section reader of the T14 revision: `_daily_rates` keeps only days with `held` (the denominator) non zero; "
            "the section of T14 names the default under Limits (contract silent) and under Not tried; no test sends such a table."
        ),
        "reproducer": "",
        "proposed_fix": (
            "Tell a day with no rows (a hole, which the data check handles) from a day with rows and a denominator of 0: keep the second in the window sums with its numerator and "
            "no rate, so that the window is whole and its value is the movement's; or keep the present default and give the withheld range a blocker or a line that says why. "
            "A test with one such day in the current window and one in the history."
        ),
        "needs_owner": False,
        "confidence": "read, not run",
    },
]


def known_findings() -> list[dict]:
    """The carried findings of the early review, in the shape of a lens finding (ids prefixed EARLY- so that no lens collides)."""
    if not EARLY.exists():
        return list(LATER)
    out = []
    for lens in json.load(open(EARLY, encoding="utf-8")):
        for f in lens["findings"]:
            if f["id"] not in CARRIED:
                continue
            evidence = (
                f"Early review of T07 and T08 (lens {lens['key']}, finding {f['id']}, {f.get('verified', '')}). "
                f"Committed text: {f.get('committed_text', '')[:900]} Task text: {f.get('task_text', '')[:900]}"
            )
            out.append(
                {
                    "id": f"EARLY-{f['id']}",
                    "severity": f["severity"],
                    "area": CARRIED[f["id"]],
                    "claim": f["claim"],
                    "evidence": evidence,
                    "reproducer": "",
                    "proposed_fix": f.get("proposed_fix", ""),
                    "needs_owner": f["id"] == "withholding-3",
                    "confidence": "read only",
                }
            )
    missing = set(CARRIED) - {f["id"].removeprefix("EARLY-") for f in out}
    if missing:
        raise SystemExit(f"carried findings not in {EARLY}: {sorted(missing)}")
    return out + LATER


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    tasks = data["tasks"]
    manual = [t for t in tasks if t["title"].lower().startswith("live run")]
    if len(manual) != 1:
        print(f"ERROR: expected one task titled 'Live run ...', found {len(manual)}", file=sys.stderr)
        return 1
    built = [t for t in tasks if t is not manual[0]]
    weight = [t["est_source_lines"] + t["est_test_lines"] for t in built]
    total = sum(weight)
    groups: list[list[dict]] = [[], [], []]
    running = 0
    for t, w in zip(built, weight):
        # the group of a task is decided by where the middle of the task falls on the cumulative scale
        index = min(2, int((running + w / 2) * 3 / total))
        groups[index].append(t)
        running += w
    if not all(groups):
        print("ERROR: a group is empty (too few tasks)", file=sys.stderr)
        return 1
    groups[2].append(manual[0])
    ranges = []
    for i, g in enumerate(groups):
        ids = [t["id"] for t in g]
        sentence = (f"the task sections of {ids[0]} to {ids[-1]} ({len(g)} sections, in document order; "
                    f"each is headed \"## Task <id>\" or \"## Manual task <id>\")")
        if i == 2:
            sentence += ", then the closing sections of the document (review, evidence, mutation table, not verified, glossary), whatever they are called"
        ranges.append([sentence])
    lines = ["Recorded assumptions (the owner has not been asked yet; the plan states each as a decision and the final report puts it to the owner; do not report the assumption itself as a defect, report only a flaw in how it was applied):"]
    for q in data.get("user_decisions", []):
        lines.append(f"- {q['id']}: {q['question']} Assumed: {q['recommended']}. {q['reason']}")
    if len(lines) == 1:
        lines.append("- none")
    print(json.dumps({"taskRanges": ranges, "ownerDecisions": "\n".join(lines), "knownFindings": known_findings()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
