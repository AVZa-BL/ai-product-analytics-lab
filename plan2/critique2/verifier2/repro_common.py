"""Shared by the repro_*.py scripts. Run each as
  cd <this folder> && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<this folder>/copy/src:<this folder>/copy:<this folder> \
     <sandbox>/.venv/bin/python repro_X.py
(`copy` is an unmodified copy of the sandbox src and tests; the fixture build takes about 40 s.)
A line `refused` means some check of the six refuses the sentence; `PASS` means no check does."""
import json, pathlib
from attack_lib import *

def verdict(r):
    x = attempt("repro", r["text"][:60], r)
    if x.error:
        return "ERROR " + x.error[:100]
    return "PASS" if x.all_pass else "refused: " + (x.allc[0][:110] if x.allc else x.claims[0][:110])

def report(expect_pass, rows):
    """rows: (label, row). Prints each verdict; `expect_pass` is the set of labels that the finding says pass."""
    got = {}
    for label, r in rows:
        v = verdict(r)
        got[label] = v
        print(f"{v[:8]:8s} | {label} | {r['text'][:100]!r}")
    bad = [l for l in expect_pass if got[l] != "PASS"]
    print("REPRODUCED" if not bad else f"NOT REPRODUCED: {bad}")

RULES = pathlib.Path(h.__file__).parent / "data" / "rules"
def rule_row(file, index, text=None, **over):
    r = dict(json.loads((RULES / file).read_text())[index]); r["id"] = "ATK"
    if text is not None: r["text"] = text
    r.update(over); return r
