"""Apply each mutation to a source file of the sandbox, run the tests that should catch it, restore the file."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
SRC = ROOT / "src/analyst_iv_diagnose"
TESTS = ["tests/test_event_frames.py", "tests/test_rules.py", "tests/test_each_form.py", "tests/test_reasons_step5.py"]

MUTATIONS = [
    ("verify_reasons.py", "T30",
     "the markers of a free-text action are looked for in the raw text, not in every reading of it",
     "    plains = _readings(sentence.text)\n", "    plains = [sentence.text]\n"),
    ("verify_reasons.py", "T30",
     "a clause that begins with the counts is a statement, whatever follows",
     "_COUNTS_SHAPE.fullmatch(text)", "_COUNTS_SHAPE.match(text)"),
    ("verify_reasons.py", "T30",
     "a clause that names what could not be checked may hold other words besides",
     "and _GLUE.fullmatch(rest.replace(_UNCHECKED, \" \")) is not None", ""),
    ("verify_reasons.py", "T30",
     "a clause that begins with the installs statement is one, whatever follows",
     "(text.startswith(installs) and INSTALLS.fullmatch(text))", "text.startswith(installs)"),
    ("verify_reasons.py", "T30",
     "the lag of an action is not cited and no line says so",
     "if _stands(cited, \"relation\", \"lag_start\", ev=gate.ev) is None:", "if False:"),
    ("verify_reasons.py", "T30",
     "the lines that read the F3 clause of an action are dropped",
     "            lines += lag\n", "            pass\n"),
    ("verify_reasons.py", "T30",
     "a reason may write the frames of the lag",
     "    if sentence.section == \"reasons\" and LAG_WORDS.search(squeezed(sentence.text)):", "    if False:"),
    ("verify_binding.py", "T30",
     "the F3 clause of an action is read as a prefix: what follows the frame is not looked at",
     "pattern.fullmatch(rest)", "pattern.match(rest)"),
    ("verify_binding.py", "T30",
     "the frames that place an event before the onset are searched in the case of the text",
     "rf\"\\b{_PRECEDES}\\b|\\bis one of \\d+ listed events?\\b\", re.IGNORECASE", "rf\"\\b{_PRECEDES}\\b|\\bis one of \\d+ listed events?\\b\""),
    ("verify_gates.py", "T30",
     "the frames that place an event before the onset are searched in the text as written, white space and all",
     "BEFORE_ONSET.search(squeezed(sentence.text))", "BEFORE_ONSET.search(sentence.text)"),
]


def run(selector: list[str]) -> tuple[bool, str]:
    done = subprocess.run(
        [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "-x", "--no-header", "-p", "no:cacheprovider", *selector],
        cwd=ROOT, capture_output=True, text=True,
    )
    failed = [line for line in done.stdout.splitlines() if line.startswith("FAILED")]
    return done.returncode != 0, (failed[0].removeprefix("FAILED ").split(" - ")[0] if failed else done.stdout.splitlines()[-1])


out = []
only = sys.argv[1:] 
for index, (name, task, change, old, new) in enumerate(MUTATIONS):
    if only and str(index) not in only:
        continue
    path = SRC / name
    text = path.read_text()
    assert text.count(old) == 1, (index, old, text.count(old))
    path.write_text(text.replace(old, new))
    try:
        failed, who = run(TESTS)
    finally:
        path.write_text(text)
    out.append({"task": task, "change": change, "caught_by": who if failed else "", "caught": failed})
    print(index, failed, who[:150], flush=True)
Path("mutations_g4.json").write_text(json.dumps(out, indent=1) + "\n")
