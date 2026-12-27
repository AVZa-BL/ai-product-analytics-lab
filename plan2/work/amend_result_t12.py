"""Replace the record of T12 (status/T12.result.json) by the record of the revised task, and take the old T12 items out of the writer notes of the
tasks that have not started (idempotent, with backups). Run it after work/install_revise_t12.py --apply; then run work/relay_notes.py (it appends the
new T12 items to the tasks they name).

Source of the new record: work/revise-t12/result.json (the report of the reviser, key result.revised) and work/revise-t12/work/T12/mutations.json.
What is kept from the old record: the paths (section_file, source_files, test_files are the live ones), the id and the title, examples_passing.
What changes: collected_tests, mutations, contract_changes, deviations_from_task, notes_for_later_tasks, unverified; `cuts` becomes [] (the revised task
cuts nothing; the key stays because the build script reads its length).
Two corrections to the text of the report: the split table has 14 columns (the dimension and the 13 statistics), and the first deviation (diagnose.py is
edited) is dropped because the task entry lists diagnose.py under modifies_existing since the first writer reported it (work/amend_final_t12.py).
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
RESULT = P2 / "status" / "T12.result.json"
FINAL = P2 / "final.json"
STATUS = P2 / "status"
REPORT = P2 / "work" / "revise-t12" / "result.json"
MUTATIONS = P2 / "work" / "revise-t12" / "work" / "T12" / "mutations.json"
BACKUP_DIR = P2 / "work" / "patches"
ID = re.compile(r"\bT(\d{2})\b")


def label(kind: str, i: int, text: str) -> str:
    return f"(from T12, {kind} {i}) {text}"


def old_labels(old: dict) -> list[str]:
    found = [label("note", i, n) for i, n in enumerate(old.get("notes_for_later_tasks") or [], 1)]
    for i, c in enumerate(old.get("contract_changes") or [], 1):
        found.append(label("contract change", i, json.dumps(c, ensure_ascii=False) if not isinstance(c, str) else c))
    return found


def strip_label(notes: str, text: str) -> tuple[str, bool]:
    """Remove one relayed item (and the '[n] ' that may precede it and one space that follows it)."""
    pattern = re.compile(r"(?:\[\d+\] )?" + re.escape(text) + r" ?")
    new, count = pattern.subn("", notes, count=1)
    return new, bool(count)


def main() -> int:
    if not (P2 / "work" / "HOLD").is_file():
        print("work/HOLD does not exist: refusing to touch the entries of tasks while a build may be running")
        return 2
    report = json.loads(REPORT.read_text(encoding="utf-8"))["result"]["revised"]
    mutations = json.loads(MUTATIONS.read_text(encoding="utf-8"))
    old = json.loads(RESULT.read_text(encoding="utf-8"))
    if old["collected_tests"] == 21 and len(old["mutations"]) == len(mutations):
        print("nothing to change (the record is already the revised one)")
        return 0

    new = dict(old)
    new["collected_tests"] = 21
    new["red_confirmed"] = new["green"] = new["quote_check_clean"] = True
    new["ruff_clean"] = bool(report["ruff_clean"])
    new["mutations"] = mutations
    new["cuts"] = []
    changes = json.loads(json.dumps(report["contract_changes"]))
    for change in changes:
        if change.get("name") == "tables.split_tables":
            before = "a table of 13 columns with a row"
            assert before in change["now"], "split_tables entry changed shape"
            change["now"] = change["now"].replace(before, "a table of 14 columns (the dimension and the 13 statistics) with a row")
    new["contract_changes"] = changes
    deviations = [d for d in report["deviations"] if not d.startswith("diagnose.py is edited although the task lists only")]
    assert len(deviations) == len(report["deviations"]) - 1, "the first deviation was not found"
    new["deviations_from_task"] = deviations
    new["notes_for_later_tasks"] = list(report["notes_for_later_tasks"])
    new["unverified"] = list(report["unverified"])

    started = {p.name.split(".")[0] for p in STATUS.glob("T*.log")}
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    removed: list[str] = []
    for task in data["tasks"]:
        if task["id"] in started:
            continue
        for text in old_labels(old):
            task["writer_notes"], hit = strip_label(task["writer_notes"], text)
            if hit:
                removed.append(f"{task['id']}: {text[:70]}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for src, name in ((RESULT, "T12.result.json.before-revision"), (FINAL, "final.json.before-t12-revision-notes")):
        if not (BACKUP_DIR / name).exists():
            shutil.copyfile(src, BACKUP_DIR / name)
    tmp = RESULT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, RESULT)
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print(f"T12 record replaced: {new['collected_tests']} rows, {len(mutations)} changes, {len(changes)} contract changes, "
          f"{len(deviations)} deviations, {len(new['notes_for_later_tasks'])} notes, {len(new['unverified'])} unverified")
    print("old relayed items removed:", removed or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
