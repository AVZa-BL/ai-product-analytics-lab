import json,glob,re,collections,sys
res={}
for f in sorted(glob.glob('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests/matrix/s*.json')):
    if f.endswith('s3.json') or f.endswith('s3_first.json'): pass
    for r in json.load(open(f)):
        res[r['id']]=r  # later files overwrite
def node(s): return s.replace('FAILED ','').split(' - ')[0].strip()
sole=collections.defaultdict(list); cnt=collections.Counter()
for i,r in sorted(res.items()):
    fl=[node(x) for x in r['failed']]
    for n in fl: cnt[n]+=1
    if len(fl)==1: sole[fl[0]].append(i)
    if not fl: print('UNCAUGHT',i,r['change'][:80])
print(len(res),'mutations done')
print('--- sole catchers (node: mutations)')
for n,ids in sorted(sole.items()): print(n.split('::',1)[-1][:150],'<-',ids)
