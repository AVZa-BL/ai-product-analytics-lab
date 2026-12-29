#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/safety
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=copy/analyst-iv-diagnose/src
rm -rf work/big/out
/usr/bin/time -v timeout 600 ../../sandbox2/analyst-iv-diagnose/.venv/bin/python -m analyst_iv_diagnose diagnose --header work/big/header.md --breakdown work/big/breakdown_big.csv --no-model --out work/big/out 2>&1 | egrep -v '^\s+(Page|Swaps|File system|Socket|Signals|Voluntary|Involuntary|Average|Major|Minor|Exit|Percent|Command)' | cut -c1-400 | tail -15
ls -la work/big/out 2>/dev/null
