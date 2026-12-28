"""Hand-made changes to the fixed code of group G2, each undone after its run."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(sys.argv[1])
OUT = Path(sys.argv[2])
PY = str(S / ".venv/bin/python")
CLI = "src/analyst_iv_diagnose/cli.py"
TABLES = "src/analyst_iv_diagnose/tables.py"
REPORT = "src/analyst_iv_diagnose/report.py"
DOCX = "src/analyst_iv_diagnose/readers/docx.py"

M = [
    ("T25", CLI, "print(_controls(one_line(line)), file=sys.stderr)", "print(_controls(line), file=sys.stderr)",
     "cli.py: _say does not make a message one line (one_line left out: a line feed is written as \\u000a instead of a space)", ["tests/test_cli.py"]),
    ("T25", CLI, "print(_controls(one_line(line)), file=sys.stderr)", "print(one_line(line), file=sys.stderr)",
     "cli.py: _say writes no control character as \\uXXXX (_controls left out)", ["tests/test_cli.py"]),
    ("T25", CLI, "print(_controls(one_line(line)), file=sys.stderr)", "print(line, file=sys.stderr)",
     "cli.py: _say prints the line as it is (the printer as it was before the fix)", ["tests/test_cli.py"]),
    ("T25", CLI, "except (RecursionError, ValueError) as error:", "except RecursionError as error:",
     "cli.py: _proposer does not catch the ValueError of an integer of over 4,300 digits", ["tests/test_cli.py"]),
    ("T25", CLI, "except (RecursionError, ValueError) as error:", "except ValueError as error:",
     "cli.py: _proposer does not catch the RecursionError of brackets nested too deep", ["tests/test_cli.py"]),
    ("T25", CLI, '''        _say("analyst-iv-diagnose: error: --no-model and --replay cannot be used together")''',
     '''        _say("status: failed", "analyst-iv-diagnose: error: --no-model and --replay cannot be used together")''',
     "cli.py: a refusal prints a `status:` line before its message (not the last line, so the tail of stderr still matches)", ["tests/test_cli.py"]),
    ("T24", TABLES, '("the window before it", window_before(header.base)),', '("the window before it", header.base.shifted(-7)),',
     "tables.py: mapping_block shifts the base window with no guard (a base in the first week of year 1 ends in PeriodError)", ["tests/test_cli.py", "tests/test_tables.py", "tests/test_report_sections.py"]),
    ("T24", REPORT, '"before": None if before is None else before.iso(),', '"before": header.base.shifted(-7).iso(),',
     "report.py: the mapping of diagnosis.json shifts the base window with no guard", ["tests/test_cli.py", "tests/test_report.py"]),
    ("T24", REPORT, '"before": None if before is None else before.iso(),', '"before": "not available" if before is None else before.iso(),',
     "report.py: diagnosis.json writes the text `not available` where the window before the base does not exist, not null", ["tests/test_cli.py", "tests/test_report.py"]),
    ("T24", TABLES, '''    if window is None:
        return "not available"''', '''    if window is None:
        return ""''',
     "tables.py: the Mapping line says nothing where the window before the base does not exist", ["tests/test_cli.py", "tests/test_tables.py"]),
    ("T02", DOCX, "        zlib.error,  # a damaged deflate stream: the archive is whole, the text part is not\n", "",
     "readers/docx.py: zlib.error is not caught with the other damage errors", ["tests/test_reader_docx.py"]),
]

results = []
for task, rel, old, new, change, tests in M:
    path = S / rel
    saved = path.read_text()
    assert saved.count(old) == 1, (change, saved.count(old))
    path.write_text(saved.replace(old, new))
    try:
        done = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", "--tb=no", *tests],
            cwd=S, capture_output=True, text=True,
        )
    finally:
        path.write_text(saved)
    failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
    errors = re.findall(r"^ERROR (\S+)", done.stdout, re.M)
    first = (failed + errors + [""])[0]
    results.append({"task": task, "change": change, "caught_by": first, "caught": done.returncode != 0, "tail": done.stdout.strip().splitlines()[-1]})
    print(results[-1], flush=True)
OUT.write_text(json.dumps(results, indent=1) + "\n")
