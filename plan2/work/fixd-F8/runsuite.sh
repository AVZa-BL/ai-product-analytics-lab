#!/bin/bash
# runsuite.sh TREE OUT [pytest args]: the whole suite of an era tree with the sandbox's venv
T=$1; O=$2; shift 2
cd "$T/analyst-iv-diagnose" || exit 2
export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true
PY=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python
PYTHONPATH=$PWD/src timeout 1500 $PY -m pytest -q "$@" > "$O" 2>&1
echo "exit $?" >> "$O"
