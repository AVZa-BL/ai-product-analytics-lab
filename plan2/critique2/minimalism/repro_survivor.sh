#!/bin/bash
# MIN-07: mutate gates.py line 494 (the unreadable-range view) in a throw-away copy and run the nine
# test files that cover it. Expect: all pass (the mutant survives).
set -e
M=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism
W=$(mktemp -d "$M/repro.XXXXXX")
cp -r "$M/t25/analyst-iv-diagnose/src" "$M/t25/analyst-iv-diagnose/tests" "$M/t25/analyst-iv-diagnose/pyproject.toml" "$W/"
find "$W" -name __pycache__ -prune -exec rm -rf {} +
sed -i '494s/base_window_unusual=False/base_window_unusual=True/' "$W/src/analyst_iv_diagnose/gates.py"
sed -n 494p "$W/src/analyst_iv_diagnose/gates.py"
cd "$W"
PYTHONPATH="$W/src:$W" /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_gates.py tests/test_gate_actions.py tests/test_rank.py tests/test_diagnose.py tests/test_ratio_pipeline.py \
  tests/test_tables.py tests/test_harness.py tests/test_premise.py tests/test_planted_ratio.py 2>&1 | tail -3
cd "$M"; rm -rf "$W"
