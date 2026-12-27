"""Take the id-pin items out of the record of T14 (status/T14.result.json) now that the lead has made the amendment in T12.

The writer of T14 found that T12's test of the first and the last id of the case's ledger fails once the families `range` and `looks`
exist, and proposed an amendment (work/T14/t12_id_pin_amendment.diff). The lead applied it to the sandbox's tests/test_ratio_pipeline.py and to T12's
section (sections/T12.md and its table row in sections/T12.tpl.md), so four items of the record are no longer true:
  deviations_from_task 1  (the test fails; the amendment must be made)
  deviations_from_task 5  (the stub and CONTRACT.md were not updated: the lead updated the stub of rank.py; CONTRACT.md holds no signature of rank)
  unverified 4            (the whole suite passes only with the amendment applied in a private copy)
  notes_for_later_tasks 1 (T12's id-pin test must be amended)
and one has a reference to the first deviation ("see the first deviation") that is reworded.
Idempotent; the old record is kept in work/patches/t14-amendment-backup/.
"""
import json
import os
import shutil
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
RESULT = P2 / "status" / "T14.result.json"
BACKUP = P2 / "work" / "patches" / "t14-amendment-backup" / "T14.result.json.before"

STARTS = {
    "deviations_from_task": (
        "tests/test_ratio_pipeline.py::test_the_ledger_of_the_case_keeps_the_ids_it_had_before",
        "The stub file contract/src/analyst_iv_diagnose/rank.py and CONTRACT.md were not updated",
    ),
    "unverified": ("The whole suite passes only in a private copy of the tree",),
    "notes_for_later_tasks": ("T12's id-pin test must be amended",),
}
REWORD = (
    "The whole suite was not run in the sandbox (the rule): it was run in a private copy of the tree (see the first deviation), and the red run",
    "The whole suite was not run in the sandbox (the rule): it was run in a private copy of the tree, and the red run",
)


def main() -> int:
    old = json.loads(RESULT.read_text(encoding="utf-8"))
    new = json.loads(json.dumps(old))
    removed = []
    for key, starts in STARTS.items():
        kept = []
        for item in new[key]:
            if any(item.startswith(s) for s in starts):
                removed.append(f"{key}: {item[:80]}")
            else:
                kept.append(item)
        new[key] = kept
    reworded = 0
    for i, item in enumerate(new["deviations_from_task"]):
        if item.startswith(REWORD[0]):
            new["deviations_from_task"][i] = item.replace(REWORD[0], REWORD[1], 1)
            reworded += 1
    if new == old:
        print("nothing to change (the record is already amended)")
        return 0
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(RESULT, BACKUP)
    tmp = RESULT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, RESULT)
    print("removed:", *removed, sep="\n  ")
    print("reworded:", reworded)
    print({k: len(new[k]) for k in STARTS})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
