import sys, collections, json
sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism/covlib')
from coverage import CoverageData
d = CoverageData('cov.data'); d.read()
files = sorted(d.measured_files())
ctxs = [c for c in d.measured_contexts() if c]
res = collections.defaultdict(lambda: collections.defaultdict(set))  # module -> testfile -> set(lines)
for c in ctxs:
    d.set_query_context(c)
    tf = [p for p in c.split('.') if p.startswith('test_')][0]
    for f in files:
        ls = d.lines(f)
        if ls:
            res[f.split('analyst_iv_diagnose/')[-1]][tf] |= set(ls)
out = {m: {t: sorted(l) for t, l in v.items()} for m, v in res.items()}
json.dump(out, open('modlines.json', 'w'))
for m in ['lifecycle.py','events.py','readers/changelog.py','readers/players.py','readers/retention.py','cohorts.py']:
    print(m, {t: len(l) for t, l in sorted(res[m].items(), key=lambda kv: -len(kv[1]))})
