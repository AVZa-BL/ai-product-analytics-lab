"""Check 5: every repository path the plan cites outside analyst-iv-diagnose (analyst-iv/, referee/, .github/, README.md, docs/...) exists in the committed repo (HEAD)."""
import re, sys, subprocess
sys.path.insert(0, '.')
from common import *
repo = '/home/user/ai-product-analytics-lab'
tracked = set(subprocess.run(['git', '-C', repo, 'ls-files'], capture_output=True, text=True).stdout.split('\n'))
pat = re.compile(r'(?<![\w/.-])((?:analyst-iv|referee|specwright|tracewright|analytics-lab|tools|\.github)/[\w./-]+\.\w+)')
seen = {}
for i, l in enumerate(plan_lines):
    for m in pat.finditer(l):
        p = m.group(1).rstrip('.,;:)')
        if p.startswith('analyst-iv-diagnose'): continue
        seen.setdefault(p, []).append(i+1)
miss = {p: ls for p, ls in seen.items() if p not in tracked}
print(len(seen), 'distinct non-diagnose paths cited;', len(miss), 'not tracked at HEAD')
for p, ls in sorted(miss.items(), key=lambda kv: kv[1][0]): print(' ', p, ls[:4], task[ls[0]-1])
# analyst-iv-diagnose paths cited in prose (not file blocks) that exist at HEAD
dg = {}
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'(?<![\w/.-])(analyst-iv-diagnose/(?:docs|README|pyproject)[\w./-]*)', l):
        dg.setdefault(m.group(1).rstrip('.,;:)'), []).append(i+1)
for p, ls in dg.items():
    print('diagnose path', p, ls[:3], 'tracked' if p in tracked else 'NOT tracked')
