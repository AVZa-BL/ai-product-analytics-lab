import sys, re, json
sys.path.insert(0, '.')
from common import *

NUM = r"\d+(?:\.\d+)?(?:\(\d+\))?"
LIST = re.compile(rf"\b(?P<doc>[Cc]ontracts?|[Dd]esign)(?: section)? (?P<refs>{NUM}(?:(?:, | and | to | or |, and |, or )(?:and )?{NUM})*)")
cites = []
for i, l in enumerate(plan_lines):
    for m in LIST.finditer(l):
        doc = m.group('doc').lower().rstrip('s')
        refs = re.findall(NUM, m.group('refs'))
        # expand "A to B"
        text = m.group('refs')
        cites.append(dict(line=i+1, task=task[i], code=mask[i], kind=kind[i], doc=doc, refs=refs, raw=m.group(0), text=text,
                          ctx=l[max(0, m.start()-160): m.end()+160]))
json.dump(cites, open('cites.json', 'w'), indent=1)
print(len(cites), 'citations;', sum(c['code'] for c in cites), 'in fenced blocks')
from collections import Counter
print(Counter((c['doc'], c['task'] is None or c['task'].startswith('§')) for c in cites))
