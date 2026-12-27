"""T14's record (status/T14.result.json) after the revision of the window value of a rate series (idempotent, with a backup).

    python3 work/amend_result_t14w.py --reviser PATH [--apply]

PATH is a JSON file with the structured result of the reviser (the object `revised` that the workflow returns: contract_changes, deviations,
notes_for_later_tasks, unverified, ...). Run it after work/install_revise_t14.py --apply and work/amend_final_t14.py --apply, and after the lead has
read the reviser's lists: it takes them as they are.

What it replaces in the record: contract_changes, deviations_from_task (= the reviser's deviations), notes_for_later_tasks, unverified (the four lists
that the reviser re-wrote against the new code); source_files and test_files (the files of the entry of final.json: created plus modified); mutations
(the installed work/T14/mutations.json; the old list must be the era's file, which the installer backed up); collected_tests (counted with
pytest --collect-only in the live project on the test files of the entry). Everything else stays: `cuts`, the flags (red_confirmed, green, ruff_clean,
quote_check_clean) and examples_passing are the lead's to re-read after the section is read; the script prints `cuts` so that it is.
What the lead takes out of the reviser's lists before they are written (the items are about the installing and about the reviser's own
notes, not about the code; each is matched by its first words, so a changed list stops the script), what is written again after the cut of
18 rows was measured against the revised code (work/revise-t14/work/T14/mutations.detail.in.json), and the numbers of the `cuts` of the record.
Dry run by default; the old record is kept once in work/patches/t14-revision-backup/T14.result.json.before.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
RESULT = P2 / "status" / "T14.result.json"
FINAL = P2 / "final.json"
MUTATIONS = P2 / "work" / "T14" / "mutations.json"
BACKUP_DIR = P2 / "work" / "patches" / "t14-revision-backup"
BACKUP = BACKUP_DIR / "T14.result.json.before"
OLD_MUTATIONS = BACKUP_DIR / "work-T14" / "mutations.json"
LIVE_PROJ = P2 / "sandbox" / "analyst-iv-diagnose"
PY = LIVE_PROJ / ".venv" / "bin" / "python"
PROJECT = "analyst-iv-diagnose/"

LISTS = (
    ("contract_changes", "contract_changes"),
    ("deviations_from_task", "deviations"),
    ("notes_for_later_tasks", "notes_for_later_tasks"),
    ("unverified", "unverified"),
)


# (list, 1-based position in the reviser's list) -> the words the item must start with; those items are taken out
DROP = {
    ("deviations_from_task", 6): "Prose of the section:",
    ("deviations_from_task", 7): "One probe script",
    ("notes_for_later_tasks", 8): "final.json lists for T14",
    ("notes_for_later_tasks", 9): "Installing:",
    ("unverified", 4): "Line coverage was not measured again",
    ("unverified", 10): "The whole suite (970)",
}
# the item that is written again, with the words it must start with
REWRITE = {
    ("unverified", 5): (
        "The earlier cut of 18 rows",
        "No cut beyond the 18 rows is claimed. A leave-one-out over the 128 changes shows that 13 of the 49 rows refuse no change that no other "
        "row refuses (among them the three rows of the smallest p, the two of `beyond_all`, the case's own test and the new row of a rate whose "
        "days weigh differently, which is kept because it is the only row that types the position of a pooled rate and the history of six "
        "windows that it makes, and because the task names `series_range` tried directly with uneven denominators); no row refuses nothing, "
        "and whether a group of the 13 could be dropped together was not checked (no set cover).",
    ),
}
APPEND = {
    ("notes_for_later_tasks", 2): (
        "A ratio headline keeps the denominators of every series",
        " No test of T14 pins the denominators of a segment (the tests read the total's alone): the task that first reads them must.",
    ),
}
CUT_OLD = (
    "With these rows in (62 rows) and out (44 rows) the same 111 hand-made changes are refused, and a line trace of the five source files "
    "run by tests/test_rank.py alone is identical (1,203 of 1,447 lines, none lost)."
)
CUT_NEW = (
    "With these rows in (67 rows) and out (49 rows) the same 126 of the 128 hand-made changes are refused (the two others are refused by "
    "neither), and a line trace of the seven source files run by tests/test_rank.py alone is identical (1,809 of 2,108 lines, none lost)."
)
CUT_LAST_OLD = "(1 row; the test is now a plain test of a base window of nothing)"
CUT_LAST_NEW = "(1 row; the refusal test keeps the rows of a base window of nothing and of a rate without its denominators)"


def trim(key: str, items: list[str]) -> list[str]:
    out = []
    for position, item in enumerate(items, 1):
        item = item if isinstance(item, str) else item
        if (key, position) in DROP:
            if not item.startswith(DROP[(key, position)]):
                raise SystemExit(f"{key}[{position}] does not start with {DROP[(key, position)]!r}: the reviser's list changed, read it again")
            continue
        if (key, position) in REWRITE:
            start, text = REWRITE[(key, position)]
            if not item.startswith(start):
                raise SystemExit(f"{key}[{position}] does not start with {start!r}: the reviser's list changed, read it again")
            item = text
        if (key, position) in APPEND:
            start, extra = APPEND[(key, position)]
            if start not in item:
                raise SystemExit(f"{key}[{position}] does not hold {start!r}: the reviser's list changed, read it again")
            item = item + extra
        out.append(item)
    return out


def recut(cuts: list[str]) -> list[str]:
    out = []
    for cut in cuts:
        cut = cut.replace(CUT_OLD, CUT_NEW).replace(CUT_LAST_OLD, CUT_LAST_NEW)
        out.append(cut)
    return out


def collect(test_files: list[str]) -> int:
    env = dict(os.environ, PYTHONPATH=str(LIVE_PROJ / "src"), PYTHONDONTWRITEBYTECODE="1")
    cmd = [str(PY), "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"] + [p[len(PROJECT):] for p in test_files]
    done = subprocess.run(cmd, cwd=LIVE_PROJ, env=env, capture_output=True, text=True)
    if done.returncode != 0:
        raise SystemExit("pytest --collect-only failed:\n" + done.stdout[-1500:] + done.stderr[-1500:])
    match = re.search(r"(\d+) tests? collected", done.stdout)
    if match:
        return int(match.group(1))
    return sum(1 for line in done.stdout.splitlines() if "::" in line)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviser", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    reviser = json.loads(Path(args.reviser).read_text(encoding="utf-8"))
    if reviser.get("revised"):
        reviser = reviser["revised"]
    raw = RESULT.read_text(encoding="utf-8")
    old = json.loads(raw)
    new = json.loads(raw)
    entry = next(t for t in json.loads(FINAL.read_text(encoding="utf-8"))["tasks"] if t["id"] == "T14")

    for key, source in LISTS:
        new[key] = trim(key, reviser[source]) if key != "contract_changes" else reviser[source]
    new["cuts"] = recut(old["cuts"])
    if any(CUT_OLD in cut for cut in new["cuts"]):
        raise SystemExit("a cut still carries the old numbers")
    new["source_files"] = entry["source_files"] + entry["modifies_existing"]
    new["test_files"] = entry["test_files"]
    if OLD_MUTATIONS.is_file() and old["mutations"] != json.loads(OLD_MUTATIONS.read_text(encoding="utf-8")) and old["mutations"] != json.loads(MUTATIONS.read_text(encoding="utf-8")):
        raise SystemExit("the record's mutations are neither the era's work/T14/mutations.json nor the installed one: read both")
    new["mutations"] = json.loads(MUTATIONS.read_text(encoding="utf-8"))
    new["collected_tests"] = collect(new["test_files"])

    print("key                      old -> new")
    for key in ("source_files", "test_files", "mutations", "contract_changes", "deviations_from_task", "notes_for_later_tasks", "unverified", "cuts"):
        print(f"  {key:24} {len(old[key])} -> {len(new[key])}")
    print(f"  {'collected_tests':24} {old['collected_tests']} -> {new['collected_tests']}")
    caught = sum(1 for m in new["mutations"] if m["caught"])
    print(f"  mutations caught: {caught} of {len(new['mutations'])}")
    print("cuts of the record (read them against the revised section; they are kept):")
    for cut in new["cuts"]:
        print("   -", cut[:200])
    if new == old:
        print("nothing to change (the record is already amended)")
        return 0
    if not args.apply:
        print("dry run: nothing written (use --apply)")
        return 0
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(RESULT, BACKUP)
    tmp = RESULT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, RESULT)
    print("record written; backup", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
