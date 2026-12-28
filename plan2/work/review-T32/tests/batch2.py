import os, re, subprocess, sys
from pathlib import Path
C = Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy2')
PY = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python'
def pytest(args, tb='short'):
    env = dict(os.environ, PYTHONPATH=str(C/'src'), PYTHONDONTWRITEBYTECODE='1', PYTEST_ADDOPTS='-p no:cacheprovider')
    d = subprocess.run([PY, '-m', 'pytest', '-q', f'--tb={tb}', '-rf', *args], cwd=C, env=env, capture_output=True, text=True)
    return d.stdout
def patched(edits, fn):
    saved = {}
    try:
        for rel, old, new in edits:
            p = C / rel
            saved.setdefault(p, p.read_text())
            t = p.read_text()
            assert t.count(old) == 1, (rel, old, t.count(old))
            p.write_text(t.replace(old, new))
        return fn()
    finally:
        for p, t in saved.items(): p.write_text(t)

MUT = [('src/analyst_iv_diagnose/gates.py', 'to <D2>; it may be incomplete', 'to <D2>; it might be incomplete')]
FILES = ['tests/test_events.py', 'tests/test_log_pipeline.py', 'tests/test_gates.py', 'tests/test_tables.py']
print('=== E1a: caveat wording changed in gates.TABLE_NOT_SHOWN only; ALL tests')
out = patched(MUT, lambda: pytest(FILES))
print('\n'.join(l for l in out.splitlines() if l.startswith('FAILED') or ' passed' in l or ' failed' in l or re.match(r'tests/.*py:\d+: ', l)))
print('=== E1b: same change; the test_events equality test deselected AND the line `assert TABLE_NOT_SHOWN["log_coverage"][0] == log.CAVEAT` deleted from test_log_pipeline')
rm = [('tests/test_log_pipeline.py', '    assert TABLE_NOT_SHOWN["log_coverage"][0] == log.CAVEAT\n', '')]
out = patched(MUT + rm, lambda: pytest(FILES + ['--deselect', 'tests/test_events.py::test_the_coverage_caveat_is_the_text_of_the_standing_blocker']))
print('\n'.join(l for l in out.splitlines() if l.startswith('FAILED') or ' passed' in l or ' failed' in l or re.match(r'tests/.*py:\d+: ', l)))
