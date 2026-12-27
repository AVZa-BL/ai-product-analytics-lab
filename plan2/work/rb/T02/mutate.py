"""Run every spec of specs.py on a private copy of the pristine tree; write results.json."""
import json
import os
import re
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PRISTINE, MUT = os.path.join(BASE, "pristine"), os.path.join(BASE, "mut")
PY = os.path.join(BASE, "../../../baseline2/venv/bin/python")
FILES = ["tests/test_ledger.py", "tests/test_reader_text.py", "tests/test_reader_docx.py",
         "tests/test_reader_table.py", "tests/test_inputs.py"]
sys.path.insert(0, BASE)
from specs import SPECS  # noqa: E402

only = sys.argv[1] if len(sys.argv) > 1 else None
if os.path.isdir(MUT):
    shutil.rmtree(MUT)
shutil.copytree(PRISTINE, MUT)
env = dict(os.environ, PYTHONPATH="src", PYTHONDONTWRITEBYTECODE="1")


def run():
    r = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE", *FILES], cwd=MUT,
                       env=env, capture_output=True, text=True, errors="replace", timeout=180)
    out = r.stdout + r.stderr
    found = re.findall(r"^(FAILED|ERROR) (\S+)", out, re.M)
    return r.returncode, found, out


code, found, out = run()
assert code == 0 and not found, "the pristine tree does not pass"
results = []
for label, edits in SPECS:
    if only and only not in label:
        continue
    touched = sorted({f for f, _, _ in edits})
    for f in touched:
        shutil.copyfile(os.path.join(PRISTINE, f), os.path.join(MUT, f))
    ok = True
    for f, old, new in edits:
        path = os.path.join(MUT, f)
        text = open(path).read()
        if text.count(old) != 1:
            print(f"!! {label}: the old text occurs {text.count(old)} times in {f}")
            ok = False
            break
        open(path, "w").write(text.replace(old, new))
    if ok:
        try:
            code, found, out = run()
        except subprocess.TimeoutExpired:
            code, found, out = 1, [("TIMEOUT", "timeout")], ""
        ids = []
        for _, node in found:
            name = node.split("::")[-1] if "::" in node else node
            if name not in ids:
                ids.append(name)
        if code == 0:
            res = {"change": label, "caught": False, "caught_by": ""}
        else:
            if not ids:
                print("!! failed with no id:", label, out[-300:])
            extra = len(ids) - 1
            res = {"change": label, "caught": True, "caught_by": ids[0] + (f" (and {extra} more)" if extra else ""), "failing": ids}
        results.append(res)
        print(("CAUGHT  " if res["caught"] else "MISSED  ") + label + (" -> " + res["caught_by"] if res["caught"] else ""))
    for f in touched:
        shutil.copyfile(os.path.join(PRISTINE, f), os.path.join(MUT, f))
json.dump(results, open(os.path.join(BASE, "results.json" if not only else "results.part.json"), "w"), indent=1)
code, found, out = run()
assert code == 0, "the tree was not restored"
print("restored; tests pass again;", len(results), "changes,", sum(1 for r in results if not r["caught"]), "missed")
