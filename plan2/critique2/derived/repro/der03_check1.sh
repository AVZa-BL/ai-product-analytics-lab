#!/usr/bin/env bash
# T37 check 1 (line 114620 of the plan): passes (exit 0) with a test file importing two names outside the nine; fails only for src.
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived/copy/analyst-iv-diagnose && grep -n '^from analyst_iv' tests/test_hostile.py && bash /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived/tools/check1.sh; echo "exit=$?"
