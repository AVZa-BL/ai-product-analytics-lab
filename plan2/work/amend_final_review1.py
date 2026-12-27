"""Amendment of final.json after the early review of T07 and T08 (idempotent): notes for tasks that have not started.
Refuses a task that has started (its writer has read its entry). Writes final.json in its exact form
(json.dumps(indent=1, ensure_ascii=False), no final newline).

* T19, T24: the private table of blank characters of tables.py is replaced by slice 1's `is_blank` (T19's copy of it);
  the earlier note said "T19 or T24 may"; now T24 does it, T19 only keeps the name public. T24 also lists T19 among its
  dependencies, since it imports from the file T19 creates.
* T28, T32, T35: the blocker `new_players_not_read` of the committed table of blockers (contract 9.5) has a firing rule
  and its clearing, which no task entry named.
* T34: the contrast lines of tables.py must read the one rule of withholding that computed_table.py reads.
"""
import json
import os
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
MARK = "Review note from the lead (early review of T07 and T08):"

NOTES = {
    "T19": (
        "T19 does not edit tables.py (the relayed note of T08 that says 'T19 or T24' is carried out by T24, which replaces the private "
        "blank table of tables.py by an import of `is_blank` from the file you create). Keep `is_blank` a public name of figures.py, kept "
        "byte for byte as slice 1 has it, and say in your report that tables.py imports it."
    ),
    "T24": (
        "In tables.py replace the private `_IGNORABLE`, `_BRAILLE_BLANK` and `_is_blank` by `from analyst_iv_diagnose.figures import is_blank` "
        "(the copy of slice 1's `is_blank` that T19 made; it answers like the private table for every one of the 1,114,112 code points, which "
        "T08 compared once, outside the tests), delete the three private definitions and the lines of the header comment of tables.py that "
        "name them, and let `_controls` call `is_blank` where it called `_is_blank`. Leave tests/test_tables.py alone (T24 is not to edit it): "
        "its 15 rows of the hidden-character test pass as they are, since the answers are the same; run them and say so. This takes the place "
        "of the 'T19 or T24 ... may be replaced' wording of the relayed note of T08. If the import makes a cycle or changes one answer, stop "
        "and say so in your deviations instead of keeping a private copy."
    ),
    "T28": (
        "compute_gates also emits the blocker `new_players_not_read` (its text and its clearing input are in `gates.TABLE_NOT_SHOWN`, built by "
        "T07) when the distinguishing prediction of the rival acquisition, `new_players_move_with_movement`, is `cannot_say`: contract 9.5 "
        "gives it as 'the rival acquisition's distinguishing prediction is cannot_say (no retention table, no lifecycle)'. Assert it on file "
        "set A, where no new-player figure is read, in a test of your own file. T32 (a players file on single-day windows) and T35 (installs "
        "from a retention table) clear it by making the prediction readable."
    ),
    "T32": (
        "The blocker `new_players_not_read` that T28 emits while the prediction `new_players_move_with_movement` is `cannot_say` must be gone "
        "when this task reads a players file on single-day windows and the prediction falls back on the lifecycle's new_change_pct: assert "
        "both (the blocker is present on the case of file set A without the players file, absent with it)."
    ),
    "T34": (
        "The contrast lines that this task adds to tables.py name the failed check that holds a contrast cell back. A contrast has no window, "
        "and `computed_table._held_back` (T07) takes an entry with no window for the current pair (`win in ('W1', None)`), while "
        "`tables._held_by` (T08) answers only for `win == 'W1'`, so a failed `partial_window` would print a bare `withheld`. Make `_held_by` "
        "answer for an entry with no window as `_held_back` does (one rule, not a second copy: let one of them call the other or move the "
        "test to a shared helper), and add a row to your own test file: a failed `partial_window` names itself on a contrast cell."
    ),
    "T25": (
        "run_diagnosis (T10) gives `DiagnoseResult.status` its own rule today (`needs_answers` when there are questions, else `ok`), and the "
        "report has another (`_status` in report.py, which says `trimmed` as well when sentences were dropped). When you write the drafting "
        "path give the result the `trimmed` case and tie the two rules with a row of your own test file: for a run that drops a sentence, "
        "the status of the result, the status line of the report (`trimmed (N sentence(s) not supported)`) and the exit status of the "
        "command (OUTPUT_EXIT) all say it."
    ),
    "T35": (
        "The blocker `new_players_not_read` (T28) must be gone on the file sets that carry a retention table (sets B and C) once the prediction "
        "`new_players_move_with_movement` reads the installs of the scope: assert it absent there and, from T28's test, present on set A."
    ),
}


def main() -> None:
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    started = {p.name.split(".")[0] for p in (P2 / "status").glob("T*.log")}
    by_id = {t["id"]: t for t in data["tasks"]}
    changed = []
    for tid, text in NOTES.items():
        assert tid not in started, f"{tid} has started: its writer has read its entry"
        t = by_id[tid]
        if text not in t["writer_notes"]:
            t["writer_notes"] = t["writer_notes"].rstrip() + f"\n\n{MARK} {text}"
            changed.append(f"{tid}: +note")
    t24 = by_id["T24"]
    if "T19" not in t24["depends_on"]:
        t24["depends_on"] = sorted([*t24["depends_on"], "T19"])
        changed.append("T24: +depends_on T19")
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("\n".join(changed) or "nothing to change")


if __name__ == "__main__":
    sys.exit(main())
