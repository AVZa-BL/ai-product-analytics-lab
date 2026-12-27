"""Correction of the entry of T13 in final.json after the task finished (idempotent, with a backup).

The entry said that the baseline of a candidate day is the mean of the base window and that a per-day baseline would give an
earlier date. The committed contract (4.3) says the baseline is anchored at the candidate day: the lowest (fall) or highest
(rise) value of the same weekday over the k_weeks weeks before it. The writer followed the contract and said so (its
deviations 1 and 2); this script makes the entry say the same, so that a reader of final.json (the critics' coverage lens)
does not report the difference as a defect of the plan. Refuses to run until T13 has a result. Writes final.json in its exact
form (json.dumps(indent=1, ensure_ascii=False), no final newline).
"""
import json
import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
BACKUP = P2 / "work" / "patches" / "final.json.before-t13-correction"

EDITS = [
    (
        "the baseline of a candidate day is the mean of the base window, and the candidate is judged over the pair of windows;",
        "the baseline is anchored at the candidate day (a fall is held to the lowest value of the same weekday over the k_weeks weeks "
        "before the candidate, a rise to the highest), and the candidate is judged over the days from it to the current window's last day;",
    ),
    (
        "(a per-day baseline would give an earlier date)",
        "(the baseline is anchored at the candidate day, as the contract says: a baseline of each day's own past gives none for a step on "
        "days 1 to 4 of the hand-built series, not an earlier date)",
    ),
    (
        "missed otherwise: the per-day baseline error that gives an earlier date",
        "missed otherwise: a baseline of each day's own past in place of the candidate day's, or the mean of the base window in place of "
        "the lowest same-weekday value of the weeks before the candidate",
    ),
]


def main() -> None:
    if not (P2 / "status" / "T13.result.json").is_file():
        raise SystemExit("T13 has no result yet: its writer reads this entry; nothing changed")
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    task = next(t for t in data["tasks"] if t["id"] == "T13")
    text = json.dumps(task, ensure_ascii=False)
    changed = []
    for old, new in EDITS:
        old_j, new_j = json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1]
        if text.count(old_j) == 1:
            text = text.replace(old_j, new_j)
            changed.append(old[:60])
        elif text.count(old_j) == 0 and text.count(new_j) == 1:
            continue  # done before
        else:
            raise SystemExit(f"the text to change is found {text.count(old_j)} time(s): {old}")
    if not changed:
        print("nothing to change")
        return
    new_task = json.loads(text)
    data["tasks"] = [new_task if t["id"] == "T13" else t for t in data["tasks"]]
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("T13 corrected:", "; ".join(changed))


if __name__ == "__main__":
    sys.exit(main())
