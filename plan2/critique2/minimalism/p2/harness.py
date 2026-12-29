"""usage: harness.py PROJECT_DIR MUTANTS_JSON EXCLUDE_CSV OUT_JSON [only_indexes...]
MUTANTS_JSON: list of {"desc","file","old","new"} (file relative to src/analyst_iv_diagnose).
Runs, for each mutant, the whole suite but the excluded test files (fast files first, -x)."""
import json, os, re, subprocess, sys, time
from pathlib import Path
proj = Path(sys.argv[1]); muts = json.load(open(sys.argv[2])); incl = set(sys.argv[3].split(","))
out = Path(sys.argv[4]); only = {int(x) for x in sys.argv[5:]}
PY = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python'
base = json.load(open(Path(__file__).with_name('filetimes.json')))
files = [f for f in sorted(incl, key=lambda f: base.get(f, 0))]
args = [f'tests/{f}.py' for f in files]
res = json.load(open(out)) if out.exists() else {}
for i, m in enumerate(muts):
    if only and i not in only: continue
    if str(i) in res and res[str(i)].get('status') != 'redo': continue
    path = proj / 'src/analyst_iv_diagnose' / m['file']
    orig = path.read_text()
    if orig.count(m['old']) != 1:
        res[str(i)] = {'desc': m['desc'], 'status': 'not-applied', 'n': orig.count(m['old'])}
        json.dump(res, open(out, 'w'), indent=1); continue
    t0 = time.time()
    try:
        path.write_text(orig.replace(m['old'], m['new']))
        p = subprocess.run([PY, '-B', '-m', 'pytest', '-x', '-q', '--tb=no', '-p', 'no:cacheprovider', *args],
                           cwd=proj, capture_output=True, text=True, timeout=1500,
                           env={**os.environ, 'PYTHONPATH': str(proj / 'src'), 'COLUMNS': '300'})
    finally:
        path.write_text(orig)
    txt = p.stdout
    failed = re.findall(r'^FAILED (.+?)(?: - |$)', txt, re.M)
    errors = re.findall(r'^ERROR (.+?)(?: - |$)', txt, re.M)
    if p.returncode == 0: st = 'SURVIVED'
    elif errors and not failed: st = 'collection-error'
    else: st = 'caught'
    res[str(i)] = {'desc': m['desc'], 'status': st, 'by': (failed or errors or [txt.strip().splitlines()[-1]])[0][:160], 'secs': round(time.time() - t0)}
    json.dump(res, open(out, 'w'), indent=1)
    print(i, st, m['desc'][:70], '|', res[str(i)]['by'][:90], flush=True)
