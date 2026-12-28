"""mut1.py <copydir> <file rel to copy> <old> <new> -- <pytest args...> : apply, run, restore; print failing tests."""
import subprocess, sys, re
from pathlib import Path
base="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests/"
copy,rel,old,new=sys.argv[1:5]
args=sys.argv[6:]
p=Path(base+copy+"/analyst-iv-diagnose/"+rel)
cur=p.read_text()
assert cur.count(old)==1,(cur.count(old),old)
p.write_text(cur.replace(old,new))
try:
    out=subprocess.run([base+"rd.sh",copy,*args,"-q","--tb=no","-rfE"],capture_output=True,text=True).stdout
finally:
    p.write_text(cur)
failed=re.findall(r"^(?:FAILED|ERROR) (\S+)",out,re.M)
print("failed:",len(failed))
for f in failed[:12]: print("  ",f)
print(out.strip().splitlines()[-1])
