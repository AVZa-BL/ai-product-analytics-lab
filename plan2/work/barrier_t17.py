"""Put the lead's barrier in front of T17, or take it away.

    python3 work/barrier_t17.py --on     create work/HOLD-T17 and put the barrier paragraph first in T17's writer_notes (final.json)
    python3 work/barrier_t17.py --off    remove work/HOLD-T17 and the paragraph

Why: the revision of T14 (the window value of a rate series, work/revise-t14) changes decompose.py, diagnose.py, computed_table.py and rank.py, and T17 edits
computed_table.py and diagnose.py. A writer of T17 that started before the revision is installed would quote the old files whole. The writer reads its entry
at its start; the paragraph tells it to wait for the file to disappear and then read the entry again.
Idempotent. final.json is written in the exact form the checkers read (json.dumps(indent=1, ensure_ascii=False), no final newline); the old file is kept in
work/patches/ once.
"""
import json
import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
HOLD = P2 / "work" / "HOLD-T17"
STATUS = P2 / "status"
BACKUP = P2 / "work" / "patches" / "final.json.before-barrier-t17"
MARK = "BARRIER OF THE LEAD (binding; do this before you read the sandbox or write any file):"

PARAGRAPH = (
    f"{MARK} the lead is changing files that this task edits (decompose.py, diagnose.py, computed_table.py, rank.py and their tests). "
    f"While the file {HOLD} exists, do nothing but wait: run  timeout 540 bash -c 'until [ ! -e {HOLD} ]; do sleep 15; done'; ls {HOLD}  "
    "again and again (each call lasts at most 9 minutes) until ls says that there is no such file. Then read this entry of final.json again from the "
    "top (the lead has removed this paragraph and may have added notes) and read the sandbox as it is then; only after that start the task. "
    "Appending a line 'waiting for the barrier' to your journal is allowed. "
)


def load() -> tuple[dict, str]:
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    return data, raw


def save(data: dict) -> None:
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, FINAL)


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("--on", "--off"):
        print(__doc__)
        return 2
    data, _ = load()
    task = next(t for t in data["tasks"] if t["id"] == "T17")
    started = (STATUS / "T17.log").exists()
    notes = task["writer_notes"]
    if sys.argv[1] == "--on":
        if started:
            print("T17 has started already: no barrier can be put in front of it")
            return 3
        HOLD.write_text("the lead is revising T14; T17 waits\n", encoding="utf-8")
        if MARK not in notes:
            task["writer_notes"] = PARAGRAPH + notes
            save(data)
        print("barrier on:", HOLD, "| T17 started:", started)
        return 0
    if HOLD.exists():
        HOLD.unlink()
    if MARK in notes:
        start = notes.index(MARK)
        end = start + len(PARAGRAPH)
        assert notes[start:end] == PARAGRAPH, "the barrier paragraph was edited"
        task["writer_notes"] = notes[:start] + notes[end:]
        save(data)
    print("barrier off | T17 started:", started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
