#!/bin/bash
# MIN-03: the two seed test files differ in their docstring, the data file and fixture filter, the
# file set ("A" or "B") and one function name; order_problems and the body are the same.
T=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests
diff "$T/test_gate_seeds.py" "$T/test_gate_seeds_retention.py"
