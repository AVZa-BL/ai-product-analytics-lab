"""T14's entry in final.json after the revision of the window value of a rate series (idempotent, with a backup).

The revision (private copy work/revise-t14, installed by work/install_revise_t14.py) edits files that T14's entry does not list:
decompose.py (T06 created it, T11 modified it) and diagnose.py (T10 created it, T12 modified it). The rule of check_final lets a task edit a file that
another task created when the editor is in a higher layer and has the creator in its dependency closure (T14 is in layer 10 and depends on T12 and
T13, which depend on T11 and T10), so the entry is made to say it: a reader of final.json (the coverage lens of the critics) would otherwise report the
extra files as undeclared edits. The entry's `risk_note` also says "diagnose.py is not edited": that sentence is replaced by what is true.

Which files: those of the private project that differ from the era snapshot work/era/T14 (the project as T14 left it). A changed file that the entry
already lists (source_files, test_files, modifies_existing) is skipped; a changed file that another task created is added to `modifies_existing`;
a file that the revision adds is added to source_files or test_files; a changed file that no task created stops the script (decide by hand).

Dry run by default; `--apply` writes final.json in its exact form (json.dumps(indent=1, ensure_ascii=False), no final newline) after a backup in
work/patches/final.json.before-t14-revision. Run it only after the revision is installed and its record has been read.
"""
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
BACKUP = P2 / "work" / "patches" / "final.json.before-t14-revision"
PROJECT = "analyst-iv-diagnose/"
OLD_SENTENCE = (
    "diagnose.py is not edited: computed_table.facts computes the range families from the typed results `decompose.analyse` returns."
)
NEW_SENTENCE = (
    "decompose.py and diagnose.py are edited only to carry the daily denominators of a rate series to computed_table.total_ranges "
    "(the window value of a rate is the sum of its numerators over the sum of its denominators); "
    "computed_table.facts computes the range families from the typed results `decompose.analyse` returns."
)


def load_installer():
    spec = importlib.util.spec_from_file_location("install_revise_t14", P2 / "work" / "install_revise_t14.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    inst = load_installer()
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    task = next(t for t in data["tasks"] if t["id"] == "T14")
    creators = {}
    for other in data["tasks"]:
        if other["id"] != "T14":
            for path in other["source_files"] + other["test_files"]:
                creators[path] = other["id"]
    priv, era = inst.files(inst.PRIV_PROJ), inst.files(inst.ERA)
    changed = sorted(rel for rel in priv if rel in era and inst.sha(priv[rel]) != inst.sha(era[rel]))
    added = sorted(rel for rel in priv if rel not in era)
    print("changed against the era:", ", ".join(changed) if changed else "none")
    print("added against the era:  ", ", ".join(added) if added else "none")
    if not changed and not added:
        print("the private project equals the era: nothing to amend (is the revision made?)")
        return 2
    stop = False
    for rel in changed:
        path = PROJECT + rel
        if path in task["source_files"] or path in task["test_files"] or path in task["modifies_existing"]:
            continue
        if path in creators:
            task["modifies_existing"].append(path)
            print(f"  modifies_existing + {path}  (created by {creators[path]})")
        else:
            print(f"  STOP: {path} changed but no task created it and T14 does not list it")
            stop = True
    for rel in added:
        path = PROJECT + rel
        key = "test_files" if rel.startswith("tests/") else "source_files"
        if path not in task[key]:
            task[key].append(path)
            print(f"  {key} + {path}  (new file of the revision)")
    if stop:
        return 3
    if OLD_SENTENCE in task["risk_note"]:
        task["risk_note"] = task["risk_note"].replace(OLD_SENTENCE, NEW_SENTENCE)
        print("  risk_note: the sentence about diagnose.py replaced")
    elif NEW_SENTENCE not in task["risk_note"]:
        print("  STOP: risk_note holds neither the old nor the new sentence; read it")
        return 3
    out = json.dumps(data, indent=1, ensure_ascii=False)
    if out == raw:
        print("nothing to change (the entry is already amended)")
        return 0
    if not apply:
        print("dry run: nothing written (use --apply)")
        return 0
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("final.json written; backup", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
