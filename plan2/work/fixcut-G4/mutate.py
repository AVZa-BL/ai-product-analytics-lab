"""Hand-made changes to the code behind the cut tests of group G4, each undone after its run.
usage: mutate.py SANDBOX_PROJECT OUT.json [name ...]   (no name: all)"""
import json
import re
import subprocess
import sys
from pathlib import Path

S = Path(sys.argv[1])
OUT = Path(sys.argv[2])
ONLY = set(sys.argv[3:])
PY = str(S / ".venv/bin/python")
FIG = "src/analyst_iv_diagnose/figures.py"
VF = "src/analyst_iv_diagnose/verify_figures.py"
DIA = "src/analyst_iv_diagnose/diagnose.py"
VER = "src/analyst_iv_diagnose/verify.py"
FIGT = ["tests/test_figures.py", "tests/test_verify_figures.py"]
VERT = ["tests/test_verify.py", "tests/test_tamper.py", "tests/test_end_to_end.py", "tests/test_cli.py"]

M = [
    ("braille-not-blank", "T19", FIG, " or char == _BRAILLE_BLANK or unicodedata", " or unicodedata",
     "figures.py: the Braille blank is not a blank character", FIGT),
    ("braille-read-as-nothing", "T19", FIG, 'read_as = " " if char == _BRAILLE_BLANK else ""', 'read_as = ""',
     "figures.py: the Braille blank is read as nothing like the other blank characters, not as a space", FIGT),
    ("zwsp-not-blank", "T19", FIG, '    return ord(char) in _IGNORABLE or char',
     '    if char == chr(0x200B):\n        return False\n    return ord(char) in _IGNORABLE or char',
     "figures.py: the zero-width space is not a blank character", FIGT),
    ("hangul-range", "T19", FIG, "        (0x115F, 0x1160),  # Hangul choseong and jungseong fillers\n", "",
     "figures.py: the Hangul fillers (U+115F, U+1160) are not in the ranges of blank characters", FIGT),
    ("readings-one", "T19", FIG, 'return ("", " ") if any(map(is_blank, _folded(text))) else ("",)', 'return ("",)',
     "figures.py: a text that holds a blank character is read one way only, as nothing", FIGT),
    ("verifier-first-reading", "T19", VF, "for blank in readings(text):", "for blank in readings(text)[:1]:",
     "verify_figures.py: a text is read in its first reading only (a blank character as nothing)", FIGT),
    ("has-brief-true", "T25", DIA, 'has_brief="brief" in request.paths\n        )', "has_brief=True\n        )",
     "diagnose.py: the closed sets are always built for a run with a brief (the draft is offered a premise section when there is no brief)",
     ["tests/test_end_to_end.py"]),
    ("has-brief-false", "T25", DIA, 'has_brief="brief" in request.paths\n        )', "has_brief=False\n        )",
     "diagnose.py: the closed sets are always built for a run with no brief (the draft is never offered a premise section)",
     ["tests/test_end_to_end.py"]),
    ("repairs-default", "T25", VER, "        max_repairs=max_repairs,\n", "        max_repairs=DEFAULT_MAX_REPAIRS,\n",
     "verify.py: the number of repairs is not the one that was asked", VERT),
    ("later-drop-unlisted", "T25", VER, "        dropped += more\n", "        pass\n",
     "verify.py: what is dropped in a later round is not listed", VERT),
]

results = []
for name, task, rel, old, new, change, tests in M:
    if ONLY and name not in ONLY:
        continue
    path = S / rel
    saved = path.read_text()
    assert saved.count(old) == 1, (name, saved.count(old))
    path.write_text(saved.replace(old, new))
    try:
        done = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=no", "-rfE", *tests],
            cwd=S, capture_output=True, text=True,
        )
    finally:
        path.write_text(saved)
    failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M) + re.findall(r"^ERROR (\S+)", done.stdout, re.M)
    results.append({
        "name": name, "task": task, "change": change,
        "caught_by": (failed + [""])[0], "caught": done.returncode != 0,
        "n_failed": len(failed), "failed_all": failed, "tail": done.stdout.strip().splitlines()[-1],
    })
    print(name, results[-1]["caught"], results[-1]["n_failed"], results[-1]["caught_by"], flush=True)
OUT.write_text(json.dumps(results, indent=1) + "\n")
