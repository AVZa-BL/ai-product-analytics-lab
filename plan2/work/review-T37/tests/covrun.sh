#!/bin/bash
# usage: covrun.sh name testfile...
H=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests
D=$H/copy
n=$1; shift
cd $D && COV_SRC=$D/src COV_OUT=$H/cov/$n.json PYTHONPATH=$D/src:$H PYTEST_ADDOPTS='-p no:cacheprovider' /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest -p covplug -q "$@" 2>&1 | tail -2
