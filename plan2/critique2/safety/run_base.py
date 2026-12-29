import json, sys, shutil, subprocess, os
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/safety")
COPY = ROOT/"copy/analyst-iv-diagnose"
sys.path.insert(0, str(COPY/"src")); sys.path.insert(0, str(COPY))
case = ROOT/"work/case"
if not case.exists():
    case.mkdir(parents=True)
    for s in ("make_files.py","gen_retention.py"):
        subprocess.run([sys.executable, str(COPY/"tests/case"/s), str(case)], check=True)
print(sorted(p.name for p in case.iterdir()))
