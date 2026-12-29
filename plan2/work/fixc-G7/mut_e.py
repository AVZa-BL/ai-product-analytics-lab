import subprocess, sys, json
W = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G7'
PY = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python'
MIN = 'most = min((event.start - first).days // 7, ((last - event.start).days + 1) // 7)'
M = {
 'e01 weeks as max': (MIN, MIN.replace('min(', 'max(', 1)),
 'e02 before side only': (MIN, 'most = (event.start - first).days // 7'),
 'e03 after side only': (MIN, 'most = ((last - event.start).days + 1) // 7'),
 'e04 no state guard': ('    if before.state != "observable" or after.state != "observable":\n        return None\n', ''),
 'e05 no size guard': ('    if before.size == 0 or after.size == 0:\n        return None\n', ''),
 'e06 abs of the change': ('change_pp=rate_from - rate_before,', 'change_pp=abs(rate_from - rate_before),'),
 'e07 last = cohort_start': ('    last = max(cell.cohort_end for cell in table.cells)\n    view = _View(table, header)\n    most', '    last = max(cell.cohort_start for cell in table.cells)\n    view = _View(table, header)\n    most'),
 'e08 first = cohort_end': ('    first = min(cell.cohort_start for cell in table.cells)\n    last = max(cell.cohort_end for cell in table.cells)\n    view = _View(table, header)\n    most', '    first = min(cell.cohort_end for cell in table.cells)\n    last = max(cell.cohort_end for cell in table.cells)\n    view = _View(table, header)\n    most'),
 'e09 least 0 (no minimum)': ('least = math.ceil(CONTRAST_MIN_DAYS / 7)', 'least = 0'),
 'e10 +1 day on the before side': (MIN, MIN.replace('(event.start - first).days // 7,', '((event.start - first).days + 1) // 7,')),
 'e11 only the most weeks, no fewer': ('for weeks in range(most, least - 1, -1):', 'for weeks in (range(most, most - 1, -1) if most >= least else ()):'),
 'e12 -1 day on the after side': (MIN, MIN.replace('((last - event.start).days + 1) // 7)', '((last - event.start).days) // 7)')),
 'e13 minimum one week more': ('least = math.ceil(CONTRAST_MIN_DAYS / 7)', 'least = math.ceil(CONTRAST_MIN_DAYS / 7) + 1'),
 'e14 one week less on both sides': (MIN, 'most = max(0, min((event.start - first).days // 7, ((last - event.start).days + 1) // 7) - 1)'),
}
tests = sys.argv[2:]
copy = W + '/' + sys.argv[1]
path = copy + '/src/analyst_iv_diagnose/cohorts.py'
orig = open(path).read()
out = {}
for name, (old, new) in M.items():
    assert orig.count(old) == 1, (name, orig.count(old))
    open(path, 'w').write(orig.replace(old, new))
    try:
        r = subprocess.run([PY, '-m', 'pytest', '-q', '--tb=no', '-rf', '--no-header', '-p', 'no:cacheprovider', *tests], cwd=copy,
                           env={**__import__('os').environ, 'PYTHONPATH': copy + '/src'}, capture_output=True, text=True, timeout=1500)
    finally:
        open(path, 'w').write(orig)
    fails = [l.split(' - ')[0][7:] for l in r.stdout.splitlines() if l.startswith(('FAILED', 'ERROR'))]
    out[name] = fails
    row = [f for f in fails if 'before-the-table-or-near-its-ends' in f]
    print(name, '| failing', len(fails), '| the row fails:', bool(row), '| failing without the row:', len(fails) - len(row), flush=True)
json.dump(out, open(W + '/mut_e_' + sys.argv[1] + '.json', 'w'), indent=1)
assert open(path).read() == orig
