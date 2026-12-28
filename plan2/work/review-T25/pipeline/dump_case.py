import shutil, sys
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set
dest = Path(sys.argv[1])
for role, path in file_set("A").items():
    shutil.copy(path, dest / path.name)
    print(role, path.name)
