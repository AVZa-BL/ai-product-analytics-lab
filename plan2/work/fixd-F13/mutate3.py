import pathlib, subprocess, sys, os
root = pathlib.Path(sys.argv[1])
env = dict(os.environ, PYTEST_ADDOPTS="-p no:cacheprovider")
path = root/"src/analyst_iv_diagnose/tables.py"
orig = path.read_text()
def one(label, edits):
    try:
        s = orig
        for old, new in edits:
            assert s.count(old) == 1, old
            s = s.replace(old, new)
        path.write_text(s)
        r = subprocess.run([str(root/".venv/bin/python"), "-m", "pytest", "-q", "tests/test_tables.py", "tests/test_report.py", "tests/test_report_sections.py", "tests/test_retention_pipeline.py", "tests/test_end_to_end.py"], cwd=root, env=env, capture_output=True, text=True)
        print(label); [print("  ", l.split(" - ")[0]) for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("  ", r.stdout.splitlines()[-1])
    finally:
        path.write_text(orig)
one("M4 aggregation key dropped", [('        "aggregation": header.aggregation,\n', '')])
one("M6 keys with no value kept", [('    return {key: value for key in HEADER_KEYS if (value := values.get(key))}\n', '    return {key: values.get(key) or "" for key in HEADER_KEYS}\n')])
one("M7 ages joined without space", [('"retention.ages": ", ".join(str(age) for age in retention.ages),', '"retention.ages": ",".join(str(age) for age in retention.ages),')])
one("M9 players keys dropped", [('        values |= {"players.active": players.active, "players.first_seen": players.first_seen}\n', '        pass\n')])
