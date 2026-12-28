#!/bin/bash
# usage: run.sh <copy-dir> <pytest args...>
C=$1; shift
cd "$C" || exit 2
export PYTHONPATH=$C/src PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS='-p no:cacheprovider'
/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest "$@"
