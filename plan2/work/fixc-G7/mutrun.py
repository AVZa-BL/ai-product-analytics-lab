"""usage: mutrun.py <copydir> <file rel to src/analyst_iv_diagnose> <old> <new> tests... -> failing nodes"""
import sys, subprocess, os
P = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
PY = P + 'sandbox2/analyst-iv-diagnose/.venv/bin/python'
copy, f, old, new, *tests = sys.argv[1:]
path = copy + '/src/analyst_iv_diagnose/' + f
orig = open(path).read()
assert orig.count(old) == 1, (orig.count(old), old)
open(path, 'w').write(orig.replace(old, new))
try:
    r = subprocess.run([PY, '-m', 'pytest', '-q', '--tb=no', '-rf', '--no-header', '-p', 'no:cacheprovider', *tests],
                       cwd=copy, env={**os.environ, 'PYTHONPATH': copy + '/src'}, capture_output=True, text=True, timeout=1500)
finally:
    open(path, 'w').write(orig)
fails = [l[:200] for l in r.stdout.splitlines() if l.startswith(('FAILED', 'ERROR'))]
print(len(fails), "failing;", r.stdout.strip().splitlines()[-1])
for l in fails:
    print("  ", l)
