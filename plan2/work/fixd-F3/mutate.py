"""Apply each mutant to verify_reasons.py, run the rows, record the first test that fails, restore."""
import json
import subprocess
import sys
from pathlib import Path

S = Path(sys.argv[1])
MUTANTS = [
    ("M1 the shape is read only in reasons",
     '*(_investigation(sentence) if sentence.action == "investigate" else []),',
     '*(_investigation(sentence) if sentence.action == "investigate" and sentence.section == "reasons" else []),'),
    ("M2 order discharged without the shape", "            and not _investigation(other)\n", ""),
    ("M3 the head may stand anywhere in the text", 'if text.startswith(f"{head}: ")', 'if f"{head}: " in text'),
    ("M4 the colon may stand with no observation after it", 'if text.startswith(f"{head}: "):', 'if text.startswith(f"{head}:"):'),
    ("M5 any source reads for the check",
     'head = f"Read the {(source or verb).replace(\'_\', \' \')} for {_label(sentence.segment)}"',
     'head = f"Read the {squeezed(sentence.text)[9:].partition(\' for \')[0]} for {_label(sentence.segment)}"'),
    ("M6 counts looked for in the whole text", "if counts not in clauses:", "if counts not in sentence.text:"),
    ("M7 the incomplete log looked for in the whole text", "if _INCOMPLETE not in clauses:", "if _INCOMPLETE not in sentence.text:"),
    ("M8 the unread phrases looked for in the whole text",
     "        if not any(phrase in clause for clause in unchecked)", "        if phrase not in sentence.text"),
    ("M9 the log's name is not taken out before the marker scan",
     'sentence.text.replace(gate.name, " ")', "sentence.text"),
    ("M10 the whole first clause is not scanned for markers",
     'sentence.text.replace(gate.name, " ")', 'sentence.text.partition(";")[2]'),
    ("M11 both not-read clauses are accepted", "not_read = _NOT_READ.get(_installs_allowed(gate, ledger))\n        if not any(",
     "not_read = _NOT_READ.get(_installs_allowed(gate, ledger))\n        if not any(clause in _NOT_READ.values() for clause in clauses) and not any("),
    ("M12 _statements refuses the not-read clause", "            or text == not_read\n", ""),
    ("M13 the ledger always allows the daily clause", 'return "daily" if stats else "none"', 'return "daily"'),
    ("M14 the ledger always allows no installs clause", 'return "daily" if stats else "none"', 'return "none"'),
    ("M15 the statement is no longer enough", 'clause == not_read\n            or (clause.startswith', 'clause == not_read\n            or (False and clause.startswith'),
    ("M16 a split_by investigation is in no frame", 'head = f"Split the change by {source}"', "return []"),
    ("M17 the segment of the frame is not the sentence's", "for {_label(sentence.segment)}\"", "for iOS\""),
    ("M18 a prior investigation of a row is written as `x`", 'text=more[0] if more else f"Read the {source} for {label}: x"', 'text=more[0] if more else "x"'),
]
TARGETS = {"M18": "tests/rules_harness.py"}
results = []
only = sys.argv[2:] or None
for label, old, new in MUTANTS:
    if only and label.split()[0] not in only:
        continue
    target = S / TARGETS.get(label.split()[0], "src/analyst_iv_diagnose/verify_reasons.py")
    original = target.read_text()
    assert original.count(old) == 1, (label, original.count(old))
    target.write_text(original.replace(old, new))
    try:
        run = subprocess.run(
            [str(S / ".venv/bin/python"), "-m", "pytest", "-q", "-x", "--tb=no", "tests/test_rules.py",
             "tests/test_reasons_step5.py", "tests/test_verify_reasons.py", "tests/test_gate_seeds.py"],
            cwd=S, capture_output=True, text=True,
        )
    finally:
        target.write_text(original)
    failed = [line for line in run.stdout.splitlines() if line.startswith("FAILED")]
    results.append({"change": label, "caught": run.returncode != 0, "caught_by": failed[0][7:] if failed else "", "tail": run.stdout.strip().splitlines()[-1]})
    print(json.dumps(results[-1]), flush=True)
