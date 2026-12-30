import pathlib, subprocess, sys, os
root = pathlib.Path(sys.argv[1])
fixed = pathlib.Path(sys.argv[2])  # work dir with *.fixed.py
env = dict(os.environ, PYTEST_ADDOPTS="-p no:cacheprovider")
MUTANTS = [
 ("tables.py", "clause dropped: no not-located / onset_days figures", '" onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"', '" more with more earlier changes"', ' (not located 0.00% and 0.16%,"', None),
]
def run(tests):
    r = subprocess.run([str(root/".venv/bin/python"), "-m", "pytest", "-q", "-x", *tests], cwd=root, env=env, capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if l.strip()][-1]
    failed = [l.split(" ")[1] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    return r.returncode, last, failed
def mutate(rel, edits, tests, label):
    path = root/rel
    orig = path.read_text()
    try:
        s = orig
        for old, new in edits:
            assert s.count(old) == 1, (label, old)
            s = s.replace(old, new)
        path.write_text(s)
        code, last, failed = run(tests)
        print(f"{label}: caught={code != 0} | {last} | {failed[:4]}")
    finally:
        path.write_text(orig)
T = ["tests/test_rank.py", "tests/test_tables.py", "tests/test_report.py"]
R = "src/analyst_iv_diagnose/tables.py"
mutate(R, [('    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"\n    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"\n', '    "- a change beyond all 12 earlier changes: 38.7% and 62.1%, more with more earlier changes"\n')], T, "M1 clause removed from _HEADLINE_RATE")
mutate(R, [("6.69%", "6.96%")], T, "M2 one figure of the clause changed (6.69 -> 6.96)")
mutate(R, [("0.00% and 0.16%", "0.00% and 0.61%")], T, "M3 not-located pair changed (0.16 -> 0.61)")
mutate(R, [('        "aggregation": header.aggregation,\n', '')], T, "M4 header_values drops the aggregation key")
mutate(R, [('    return {key: value for key in HEADER_KEYS if (value := values.get(key))}\n', '    return {key: value for key, value in values.items() if value}\n')], T, "M5 header_values in dict order, not HEADER_KEYS order")
mutate(R, [('    return {key: value for key in HEADER_KEYS if (value := values.get(key))}\n', '    return {key: values.get(key) or "" for key in HEADER_KEYS}\n')], T, "M6 header_values keeps keys with no value")
mutate(R, [('"retention.ages": ", ".join(str(age) for age in retention.ages),', '"retention.ages": ",".join(str(age) for age in retention.ages),')], ["tests/test_tables.py", "tests/test_report.py", "tests/test_retention_pipeline.py"], "M7 retention.ages joined without a space")
