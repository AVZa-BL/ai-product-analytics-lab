"""CIT-09 (documents the plan cites that the repository will not hold), CIT-08 (battery wording of T30), CIT-11 (Amendment 2 vs the origin headers)."""
import re, sys
sys.path.insert(0, '.')
from common import *
txt = plan_lines
pats = {'the notes of the build / the notes record|place|say': r'notes of the build|[Tt]he notes (?:record|place|say)|the build notes',
        'the planning record': r'planning record'}
for k, p in pats.items():
    ls = [i+1 for i, l in enumerate(txt) if re.search(p, l)]
    print(k, len(ls), ls)
stmt = [i+1 for i, l in enumerate(txt) if re.search(r'(notes|record)[^.]{0,80}(not (part of|delivered|in) the repository|are not delivered)', l)]
print('lines saying that the notes or the planning record are not delivered:', stmt)
print('lines saying that the tools are not delivered:', [i+1 for i, l in enumerate(txt) if 'not part of the repository' in l or 'are not delivered' in l])
# CIT-08
c = CONTRACT.read_text()
bat = re.findall(r'^\| ([A-Za-z0-9]+) \| [^|]+ \| “', c[c.index('### 8.7'):c.index('### 8.8')], flags=re.M)
print('committed battery tags:', bat)
print('T30 L79384:', txt[79383][txt[79383].find('and seven rows'):][:170])
print('T30 L73166:', txt[73165][:150])
# CIT-11
orig = set()
cur = None
for i, l in enumerate(txt):
    m = re.match(r'<!-- file: (\S+) -->', l)
    if m: cur = (m.group(1), i)
    if cur and i <= cur[1]+4 and l.startswith('# Origin:'): orig.add(cur[0].rsplit('/', 1)[-1])
design_eight = ['errors.py', 'vocab.py', 'ledger.py', 'text.py', 'docx.py', 'problems.py', 'fence.py', 'repair.py']
print('design 3 owned modules with an origin header in the plan:', [m for m in design_eight if m in orig], 'without:', [m for m in design_eight if m not in orig])
print('Amendment 2 text:', [l for l in txt if l.startswith('- **Amendment 2.**')][0][:170])
