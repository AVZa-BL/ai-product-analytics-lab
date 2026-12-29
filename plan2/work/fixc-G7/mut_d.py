import subprocess, os, sys
W = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G7'
PY = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python'
copy = W + '/d'
path = copy + '/src/analyst_iv_diagnose/tables.py'
orig = open(path).read()
M = {
 'X2 a stray last line of retention_tables': ('''            f"{names} {verb} in the file and not declared in the header: listed, not compared"
        )
    return lines
''', '''            f"{names} {verb} in the file and not declared in the header: listed, not compared"
        )
    return [*lines, "stray"]
'''),
 'X3 a stray last line of installs_table': ('    return [*table, "", *_INSTALLS_NULL_RATES]\n', '    return [*table, "", *_INSTALLS_NULL_RATES, "stray"]\n'),
 'X4 a stray first line of installs_table': ('    return [*table, "", *_INSTALLS_NULL_RATES]\n', '    return ["stray", *table, "", *_INSTALLS_NULL_RATES]\n'),
}
tests = ['tests/test_retention_pipeline.py', 'tests/test_tables.py', 'tests/test_report_sections.py', 'tests/test_report.py', 'tests/test_computed_table.py', 'tests/test_gate_states_retention.py']
for name, (old, new) in M.items():
    assert orig.count(old) == 1, name
    open(path, 'w').write(orig.replace(old, new))
    try:
        r = subprocess.run([PY, '-m', 'pytest', '-q', '--tb=no', '-rf', '--no-header', '-p', 'no:cacheprovider', *tests], cwd=copy,
                           env={**os.environ, 'PYTHONPATH': copy + '/src'}, capture_output=True, text=True, timeout=1500)
    finally:
        open(path, 'w').write(orig)
    fails = [l.split(' - ')[0][7:] for l in r.stdout.splitlines() if l.startswith(('FAILED', 'ERROR'))]
    print(name, '|', r.stdout.strip().splitlines()[-1], flush=True)
    for f in fails: print('    ', f)
assert open(path).read() == orig
