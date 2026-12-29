#!/bin/bash
# usage: run.sh <copydir> pytest-args...
B=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
C=$1; shift
cd $C
PYTHONPATH=$C/src $B/sandbox2/analyst-iv-diagnose/.venv/bin/python -B -m pytest -q -p no:cacheprovider "$@"
