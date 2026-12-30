import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/r4cs-S3")
import claims
mine, theirs, *names = sys.argv[1:]
heavy = claims.load(mine, theirs)[0]
for n in names:
    print(f"--- {n}")
    print(heavy[n][:int(1400)])
