import sys, collections, json
sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism/covlib')
from coverage import CoverageData
d = CoverageData(sys.argv[1]); d.read()
files = sorted(d.measured_files())
ctxs = [c for c in d.measured_contexts() if c]
print(len(files), 'files', len(ctxs), 'contexts', file=sys.stderr)
by = {}   # ctx -> set of (file, arc)
arc_ctx = collections.defaultdict(set)  # (file,arc) -> set(ctx)
for c in ctxs:
    d.set_query_context(c)
    s = set()
    for f in files:
        a = d.arcs(f)
        if a:
            for arc in a: s.add((f.split('analyst_iv_diagnose/')[-1], arc))
    by[c] = s
    for x in s: arc_ctx[x].add(c)
def fileof(c):
    # context like 'tests.test_events.test_x' or 'test_events.test_x'
    parts = c.split('.')
    for p in parts:
        if p.startswith('test_'): return p
    return c
out = {'by_ctx': {c: sorted(map(str, by[c])) for c in by} if False else None}
# per file unique arcs
fileset = collections.defaultdict(set)
for c, s in by.items(): fileset[fileof(c)] |= s
fcount = collections.defaultdict(set)
for f, s in fileset.items():
    for x in s: fcount[x].add(f)
res = {}
for f, s in sorted(fileset.items()):
    uniq = [x for x in s if len(fcount[x]) == 1]
    res[f] = (len(s), len(uniq))
json.dump({'files': res}, open(sys.argv[2], 'w'), indent=1)
for f, (n, u) in sorted(res.items(), key=lambda kv: kv[1][1]):
    print(f"{f:36s} arcs {n:5d} unique-to-file {u:4d}")
# per-context unique
uc = {}
for c, s in by.items():
    uc[c] = sum(1 for x in s if len(arc_ctx[x]) == 1)
json.dump(uc, open(sys.argv[2] + '.ctx.json', 'w'))
