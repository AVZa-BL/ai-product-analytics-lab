"""Apply one mutation to the sandbox, run the tests of the group, restore the file from patches/fixd-F11/after."""
import json, shutil, subprocess, sys
from pathlib import Path

PLAN = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = PLAN / "sandbox2/analyst-iv-diagnose"
AFTER = PLAN / "work/patches/fixd-F11/after"
R = "readers/retention.py"
PL = "readers/players.py"
Q = "quality.py"
MUT = [
    ("T33a", R, "    _refuse_a_column_with_no_total(table, segment_columns)\n", "", "the guard is not called"),
    ("T33b", R, "    if len(lacking) == 1:\n", "    if len(lacking) >= 1:\n", "two columns with no total are refused as one"),
    ("T33c", R, '        if "all" not in {row[table.header.index(name)] for row in table.rows}\n',
     '        if "all" not in {row[table.header.index(name)].casefold() for row in table.rows}\n', "All is read as the total label"),
    ("T33d", R, "    _refuse_a_column_with_no_total(table, segment_columns)\n    _refuse_too_many_values(table, segment_columns)\n",
     "    _refuse_too_many_values(table, segment_columns)\n    _refuse_a_column_with_no_total(table, segment_columns)\n", "the guard runs after the limit on the values"),
    ("T33e", R, "    if len(lacking) == 1:\n", "    if len(lacking) == 1 and len(segment_columns) > 1:\n", "a table with one segment column and no total row is read"),
    ("T33f", R, '        if "all" not in {row[table.header.index(name)] for row in table.rows}\n',
     '        if "all" not in {row[table.header.index(name)] for row in table.rows[:1]}\n', "only the first row is asked for all"),
    ("T33g", R, "    if len(lacking) == 1:\n",
     "    split = {row[table.header.index(n)] for n in segment_columns if n not in lacking for row in table.rows}\n    if len(lacking) == 1 and split - {'all'}:\n",
     "a column with no total is refused only when another column splits some row"),
    ("T31a", PL, '        if not player:\n            note(line, "player_id", player, "is not a player id; a row names a player")\n', "", "an empty id is not refused"),
    ("T31b", PL, "        if not player or when is None or seen is None:\n", "        if when is None or seen is None:\n", "an empty id goes on to the repeat check"),
    ("T31c", PL, '        if not player:\n            note(', '        if player == "x":\n            note(', "no id is refused (mutant of the condition)"),
    ("T34a", Q, "    if data is not None and retention is not None:\n        faults = [*_other_letters(data, retention), *faults]\n", "", "the spelling is not checked"),
    ("T34b", Q, "            if column != dim:\n", "            if False:\n", "a column in other letters is not named"),
    ("T34c", Q, "            for seg in sorted(held - set(values)):\n", "            for seg in sorted(held):\n", "a value that is spelled alike is a fault too"),
    ("T34d", Q, "                    (value for value in values if value.casefold() == seg.casefold()), None\n",
     "                    (value for value in values if value == seg), None\n", "a value is compared with the case kept"),
    ("T34e", Q, "                if other is not None:\n", "                if True:\n", "a value that the breakdown lacks is a fault"),
    ("T34f", Q, "            if column.casefold() != dim.casefold():\n", "            if column != dim:\n", "a column is matched with the case kept"),
    ("T34g", Q, "            for seg in sorted(held - set(values)):\n", "            for seg in sorted(held - set(values), reverse=True):\n", "the faults come in reverse order"),
    ("T34h", Q, "    for column in table.segment_columns:\n        held = {cell.seg for cell in table.cells if cell.dim == column}\n",
     "    for column in table.segment_columns[:0]:\n        held = {cell.seg for cell in table.cells if cell.dim == column}\n", "no column is looked at"),
]
which = sys.argv[1]
EXTRA = sys.argv[2:]
mut = next(m for m in MUT if m[0] == which)
name, rel, old, new, what = mut
path = SB / "src/analyst_iv_diagnose" / rel
text = path.read_text()
assert text.count(old) == 1, (which, text.count(old))
path.write_text(text.replace(old, new))
try:
    run = subprocess.run(
        [str(SB / ".venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
         *(EXTRA or ["tests/test_retention_reader.py", "tests/test_players.py", "tests/test_retention_pipeline.py"])],
        cwd=SB, capture_output=True, text=True,
    )
finally:
    shutil.copy(AFTER / rel, path)
tail = run.stdout.strip().splitlines()
failed = [l.split(" - ")[0].replace("FAILED ", "") for l in tail if l.startswith("FAILED")]
print(json.dumps({"id": which, "what": what, "caught": run.returncode != 0,
                  "failures": failed, "summary": tail[-1]}))
