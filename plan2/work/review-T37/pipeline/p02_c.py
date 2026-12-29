import sys, re
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *
code, err, out, md, js, o = run(files("C"))
(BASE/"outC.md").write_text(md)
for t in ("## What moved","## Outside the usual range?","## Retention","## Installs"):
    print(t); print("\n".join(l[:300] for l in section(md,t))); 
i = md.index("ev5 iOS 3.4")
print(md[i:i+2200])
