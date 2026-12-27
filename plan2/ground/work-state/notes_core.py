import sys,re
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state')
t=(W/'notes'/f'{sys.argv[1]}.txt').read_text()
m=re.search(r'What the finished tasks before you tell you',t)
core=t[:m.start()] if m else t
rel=''
m2=re.search(r'Notes of finished tasks, relayed by the lead[^:]*:',t)
if m2:
    end=t.find('\n## assertions')
    rel=t[m2.end():end]
print(core)
if len(sys.argv)>2 and sys.argv[2]=='rel': print('\n--- RELAYED:',rel)
