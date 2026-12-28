import re,glob,collections,sys
base='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/'
counts=collections.defaultdict(lambda: collections.Counter())  # name -> file -> n
for f in glob.glob('collect/*.txt'):
    fn=f.split('/')[-1][:-4]
    for l in open(f):
        m=re.match(r'tests/(\w+)\.py::(\w+)',l.strip())
        if m: counts[m.group(2)][m.group(1)]+=1
for t in range(18,26):
    txt=open(f'{base}sections/T{t}.md').read().split('\n')
    print('=== T%d'%t)
    seen=set()
    for i,l in enumerate(txt,1):
        m=re.match(r'\|\s*`(test_\w+)`(?:[^|]*?\((\d+) rows?\))?[^|]*\|',l)
        if not m: continue
        name,n=m.group(1),m.group(2)
        seen.add(name)
        act=counts.get(name)
        if act is None:
            print(f'  line {i}: {name} NOT COLLECTED in any file'); continue
        total=sum(act.values())
        if n is not None and int(n)!=total:
            print(f'  line {i}: {name} states {n} rows, collected {dict(act)}')
        elif n is None and total!=1:
            print(f'  line {i}: {name} states no row count, collected {dict(act)}')
