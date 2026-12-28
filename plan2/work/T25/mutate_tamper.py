import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/T25")
import mutate
mutate.TESTS = ["tests/test_tamper.py"]
from mutations_list import MUTATIONS
mutate.main(MUTATIONS, {1, 2, 3, 4, 5, 8, 11, 12})
