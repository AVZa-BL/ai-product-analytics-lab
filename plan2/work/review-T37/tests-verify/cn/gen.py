import sys, shutil
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests")
import case_data
f = case_data.case_files()
shutil.copytree(f, "data", dirs_exist_ok=True)
print(sorted(p.name for p in f.iterdir()))
