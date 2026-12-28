#!/bin/bash
# rs.sh <statedir name e.g. T22-pre> <pytest args>
S=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
C=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests/states/$1/analyst-iv-diagnose
shift
cd $C
export PYTEST_ADDOPTS='-p no:cacheprovider'
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=$C/src:$C
exec $S/.venv/bin/python -m pytest "$@"
