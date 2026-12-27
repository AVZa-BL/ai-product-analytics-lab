import sys,re
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state')
t=(W/'notes'/f'{sys.argv[1]}.txt').read_text()
# drop boilerplate paragraphs
paras=t.split('\n\n')
keep=[]
for p in paras:
    if p.startswith(('Form rule from the lead','Citation rule from the lead','Evidence rule from the lead')): continue
    keep.append(p)
t='\n\n'.join(keep)
a=int(sys.argv[2]) if len(sys.argv)>2 else 0
b=int(sys.argv[3]) if len(sys.argv)>3 else len(t)
print(t[a:b])
