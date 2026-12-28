"""Run hand-made changes of the G2 fix: each is applied, the tests run, the file restored."""
import json, subprocess, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
SRC = "src/analyst_iv_diagnose/"
MUT = [
 ("T26", SRC+"readers/changelog.py", 'return text.partition(":")[0].strip()', 'return text.partition(": ")[0].strip()',
  "an event's name ends at the first colon followed by a space, not at the first colon", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", 'return " ".join(cell.split())', 'return cell',
  "a cell's runs of white space and its line breaks are kept", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", 'scope, text = _one_line(record["scope"]), _one_line(record["text"])', 'scope, text = record["scope"], _one_line(record["text"])',
  "the scope is read without its white space made one space", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", "                    text=text,\n", '                    text=record["text"],\n',
  "the event keeps the raw text of the cell, and only its name is read from the collapsed text", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", 'return " | " in f" {cell} "', 'return " | " in cell',
  "a cell is cut by ` | ` only when it holds one (not when it begins with `| ` or ends with ` |`)", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", '        elif _holds_bar(scope):\n            failures.append(("scope", _HOLDS_BAR))\n', '',
  "a scope that holds ` | ` is read", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", '        elif _holds_bar(text):\n            failures.append(("text", _HOLDS_BAR))\n', '',
  "a text that holds ` | ` is read", ["tests/test_changelog.py"]),
 ("T26", SRC+"readers/changelog.py", '        elif _holds_bar(text):', '        elif _holds_bar(record["text"]):',
  "the text is tested for ` | ` before its line breaks are made spaces", ["tests/test_changelog.py"]),
 ("T30", SRC+"verify_binding.py", "for event in sorted(events, key=lambda e: (-len(e.name), e.id != sentence.event)):", "for event in events:",
  "the names of the events are taken out of the text in file order", ["tests/test_event_frames.py"]),
 ("T30", SRC+"verify_binding.py", "key=lambda e: (-len(e.name), e.id != sentence.event)", "key=lambda e: -len(e.name)",
  "the longest name is taken first and of two events with one name the first in the file", ["tests/test_event_frames.py"]),
 ("T30", SRC+"verify_binding.py", "key=lambda e: (-len(e.name), e.id != sentence.event)", "key=lambda e: e.id != sentence.event",
  "of the names, the declared event's is taken first and the longest not first", ["tests/test_event_frames.py"]),
 ("T30", SRC+"verify_binding.py", "key=lambda e: (-len(e.name), e.id != sentence.event)", "key=lambda e: (len(e.name), e.id != sentence.event)",
  "the shortest name is taken first", ["tests/test_event_frames.py"]),
 ("T30", SRC+"verify_binding.py", "event_name(fields[-1]), dates, kind, words", 'fields[-1].partition(": ")[0], dates, kind, words',
  "check 3 reads an event's name up to the first colon followed by a space", ["tests/test_event_frames.py"]),
 ("T30", SRC+"verify_figures.py", "(fields[0], event_name(fields[-1]))", '(fields[0], fields[-1].partition(": ")[0])',
  "check 2 reads an event's name up to the first colon followed by a space", ["tests/test_event_frames.py"]),
 ("T32", SRC+"tables.py", "names = {gate.ev: gate.name for gate in gates.events}", "names = {gate.ev: gate.scope for gate in gates.events}",
  "the named-cause row takes the scope of an event for its name", ["tests/test_gate_states.py"]),
]
only = sys.argv[1:] 
out = []
for n, (task, rel, old, new, change, tests) in enumerate(MUT, 1):
    if only and str(n) not in only: continue
    path = P / rel
    original = path.read_text()
    assert original.count(old) == 1, (n, old)
    path.write_text(original.replace(old, new))
    try:
        r = subprocess.run([str(P/".venv/bin/python"), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests],
                           cwd=P, capture_output=True, text=True)
    finally:
        path.write_text(original)
    lines = r.stdout.strip().splitlines()
    failed = [l for l in lines if l.startswith("FAILED")]
    caught = r.returncode != 0
    by = failed[0].split(" - ")[0].replace("FAILED ", "") if failed else None
    print(n, task, "CAUGHT" if caught else "NOT CAUGHT", by, "|", change, flush=True)
    out.append({"task": task, "change": change, "caught_by": by or "", "caught": caught})
json.dump(out, open(str(P.parent.parent) + "/work/fixb-G2/mutations_run%s.json" % ("_" + "_".join(only) if only else ""), "w"), indent=1)
