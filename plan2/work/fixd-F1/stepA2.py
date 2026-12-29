import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
t = S + "tests/test_periods.py"
cut(t, '''# The case: week 48 of 2026 against week 47, and week 46 before that.
CURRENT = span("2026-11-23", "2026-11-29")
BASE = span("2026-11-16", "2026-11-22")
BEFORE = span("2026-11-09", "2026-11-15")
''', '''# The case: week 48 of 2026 against week 47.
CURRENT = span("2026-11-23", "2026-11-29")
BASE = span("2026-11-16", "2026-11-22")
''')
