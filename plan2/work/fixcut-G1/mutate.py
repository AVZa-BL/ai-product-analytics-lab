"""Hand-made mutations of the shape check in verify_reasons.py, each run on a private copy."""

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
COPY = HERE / "copy"
SB = HERE.parent.parent / "sandbox2" / "analyst-iv-diagnose"
FILE = COPY / "src" / "analyst_iv_diagnose" / "verify_reasons.py"
TESTS = ["tests/test_verify_reasons.py", "tests/test_rules.py"]
RX = '_CLAUSE: Final = re.compile(r"[;:]|[,.](?!\\d)")'

M = [
    ('lines = _shape(sentence) if sentence.section == "reasons" else []', "lines = _shape(sentence)",
     "D15 reads the text shape in every hypothesis, the investigations of the recommendations too"),
    ('_FRAME: Final = " is one hypothesis for "', '_FRAME: Final = " hypothesis for "',
     "D15 takes any text that holds `hypothesis for` for the frame"),
    (RX, '_CLAUSE: Final = re.compile(r"[;:]|[.](?!\\d)")',
     "D15 does not read a comma as a second clause"),
    (RX, '_CLAUSE: Final = re.compile(r"[:]|[,.](?!\\d)")',
     "D15 does not read a semicolon as a second clause"),
    (RX, '_CLAUSE: Final = re.compile(r"[;]|[,.](?!\\d)")',
     "D15 does not read a colon as a second clause"),
    (RX, '_CLAUSE: Final = re.compile(r"[;:]|[,](?!\\d)")',
     "D15 does not read a full stop inside the text as the end of a sentence"),
    (RX, '_CLAUSE: Final = re.compile(r"[;:,]|[.](?!\\d)")',
     "D15 reads the comma of a thousands figure as a second clause"),
    (RX, '_CLAUSE: Final = re.compile(r"[;:]|[,](?!\\d)|[.]")',
     "D15 reads the decimal point of a figure or a version as a second clause"),
    ('shaped = rest.endswith(".") and all(', "shaped = all(",
     "D15 does not ask for the full stop at the end"),
    ("phrase.strip() and _FRAME not in phrase", "bool(phrase) and _FRAME not in phrase",
     "D15 takes a blank subject for a subject"),
    ("phrase.strip() and _FRAME not in phrase", "_FRAME not in phrase",
     "D15 does not ask for a subject and an object"),
    ("phrase.strip() and _FRAME not in phrase", "phrase.strip()",
     "D15 allows the frame again after the object"),
    ("not _CLAUSE.search(phrase)", 'not _CLAUSE.search("" if phrase is subject else phrase)',
     "D15 reads a second clause in the object only"),
    ("not _CLAUSE.search(phrase)", 'not _CLAUSE.search(phrase if phrase is subject else "")',
     "D15 reads a second clause in the subject only"),
    ('said = "shape: write', 'said = "form: write',
     "the problem of a text that is out of shape does not start with `D15 shape`"),
]


def run(item):
    old, new = item[0], item[1]
    text = FILE.read_text()
    assert text.count(old) == 1, (old, text.count(old))
    FILE.write_text(text.replace(old, new))
    try:
        env = {
            "PATH": "/usr/bin:/bin",
            "PYTHONPATH": f"{COPY / 'src'}:{COPY}",
            "PYTEST_ADDOPTS": "-p no:cacheprovider",
        }
        done = subprocess.run(
            [str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "--tb=no", "-rf"],
            cwd=COPY, capture_output=True, text=True, env=env,
        )
    finally:
        FILE.write_text(text)
    return re.findall(r"^FAILED (\S+)", done.stdout, re.MULTILINE), done.stdout.strip().splitlines()[-1]


results = []
for item in M:
    failed, tail = run(item)
    results.append({"change": f"verify_reasons: {item[2]}", "failed": failed, "tail": tail})
    print("caught" if failed else "NOT CAUGHT", item[2], "|", tail, "|", failed[:2], flush=True)
(HERE / "mutations.run.json").write_text(json.dumps(results, indent=1))
