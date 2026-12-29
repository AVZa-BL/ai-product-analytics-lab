"""usage: mut.py: apply each mutation to the sandbox file, run its tests, restore the file byte for byte."""
import json, os, subprocess, sys
SB = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
PY = SB + "/.venv/bin/python"
RET = "src/analyst_iv_diagnose/readers/retention.py"
DIA = "src/analyst_iv_diagnose/diagnose.py"
RT = ["tests/test_retention_reader.py", "-k", "very_many"]
PT = ["tests/test_retention_pipeline.py", "-k", "cannot_be_read or names_the_retention_table"]
MUTS = [
    ("T33", RET, RT, "a segment value count at the limit is refused", "    if total > _MAX_SEGMENT_VALUES:", "    if total >= _MAX_SEGMENT_VALUES:"),
    ("T33", RET, RT, "the `all` of a column is counted as a value", '''}''' and "        for name in segment_columns\n    }\n    total", "        for name in segment_columns\n    }\n    held = {name: values | {'all'} for name, values in held.items()}\n    total"),
    ("T33", RET, RT, "only the largest column is counted, not the columns together", "    total = sum(len(values) for values in held.values())", "    total = max((len(values) for values in held.values()), default=0)"),
    ("T33", RET, RT, "the message names the first column, not the one with the most values", "        most = max(held, key=lambda name: len(held[name]))", "        most = next(iter(held))"),
    ("T33", RET, RT, "the limit is never applied", "    if total > _MAX_SEGMENT_VALUES:", "    if False:"),
    ("T34", DIA, PT, "the cause of a retention headline with no cohort at its age is never named", "                cause = _unreached(table, header, windows, age) or str(error)", "                cause = str(error)"),
    ("T34", DIA, PT, "a window with some cell that is not yet observable is called one that no cohort has reached", '        if states == {"not_yet_observable"}:', '        if "not_yet_observable" in states:'),
    ("T34", DIA, PT, "a header without retention keys is read as if it had them", "        if header.retention is None:\n            return replace(stopped, questions=(_NEEDS_RETENTION,))", "        if False:\n            return replace(stopped, questions=(_NEEDS_RETENTION,))"),
    ("T34", DIA, PT, "an age after the headline's whose rate cannot be taken stops the run", "                refusal = f\"the retention at D{age} cannot be taken: {cause}\"\n            continue\n", "                refusal = f\"the retention at D{age} cannot be taken: {cause}\"\n            raise\n"),
    ("T34", DIA, PT, "any age whose rate cannot be taken, not only the headline's, makes the refusal", "            if age == spec.ages[0]:\n                cause", "            if True:\n                cause"),
    ("T34", DIA, PT, "the too-large question blames the retention table whatever its largest family", '    if retention is not None and max(families, key=lambda name: families[name]) == "retention":', "    if retention is not None:"),
    ("T34", DIA, PT, "the ages of the table are always counted in the singular", "    return f\"{values} segment values and {ages} age{'' if ages == 1 else 's'}\"", "    return f\"{values} segment values and {ages} age\""),
    ("T34", DIA, PT, "the too-large question counts the segment values by their text and not by column", "    values = len({(cell.dim, cell.seg) for cell in table.cells if cell.dim is not None})", "    values = len({cell.dim for cell in table.cells if cell.dim is not None})"),
]
only = sys.argv[1:]
out = []
for i, (task, path, args, change, old, new) in enumerate(MUTS):
    if only and str(i) not in only:
        continue
    full = os.path.join(SB, path)
    src = open(full, "rb").read()
    text = src.decode()
    assert text.count(old) == 1, (i, change, text.count(old))
    open(full, "w").write(text.replace(old, new))
    try:
        r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *args], cwd=SB, capture_output=True, text=True, timeout=900)
    finally:
        open(full, "wb").write(src)
    failed = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
    caught_by = failed[0].split(" - ")[0].replace("FAILED ", "") if failed else ""
    out.append({"task": task, "change": change, "caught_by": caught_by, "caught": r.returncode != 0})
    print(i, r.returncode != 0, caught_by[:140], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "mutation_results.json"), "w"), indent=1)
