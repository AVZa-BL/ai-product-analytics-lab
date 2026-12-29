#!/usr/bin/env bash
# test_independence on a copy with hostile files: expect "27 passed" though every file defeats the guard.
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived/copy/analyst-iv-diagnose && ls src/analyst_iv_diagnose/_hidden.py tests/data/_hostile.json tests/test_hostile.py
PYTHONPATH=$PWD/src /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived/../../sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_independence.py 2>&1 | tail -2
