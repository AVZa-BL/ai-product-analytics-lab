#!/bin/bash
# usage: run.sh <copydir> pytest-args...
D=$1; shift
cd $D && PYTHONPATH=$D/src PYTEST_ADDOPTS='-p no:cacheprovider' /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest "$@"
