import pathlib, subprocess, sys, os
root = pathlib.Path(sys.argv[1])
env = dict(os.environ, PYTEST_ADDOPTS="-p no:cacheprovider")
path = root/"src/analyst_iv_diagnose/tables.py"
orig = path.read_text()
old = '        "time_zone": header.time_zone,\n'
new = '        "time_zone": header.time_zone + "!",\n'
assert orig.count(old) == 1
try:
    path.write_text(orig.replace(old, new))
    r = subprocess.run([str(root/".venv/bin/python"), "-m", "pytest", "-q", "tests/test_tables.py", "tests/test_report.py", "tests/test_report_sections.py"], cwd=root, env=env, capture_output=True, text=True)
    print([l for l in r.stdout.splitlines() if l.startswith("FAILED")][:12])
    print(r.stdout.splitlines()[-1])
finally:
    path.write_text(orig)
