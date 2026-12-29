#!/usr/bin/env bash
# usage: runasm.sh LOGNAME   (runs assemble.sh with the plan environment, log in work/assemble2/LOGNAME.log)
export P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=$P2/sandbox2 PLAN_BASELINE=$P2/baseline3 PLAN_CONTRACT=$P2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK=$P2/work PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true
cd $P2
bash assemble.sh > work/assemble2/$1.log 2>&1
echo "EXIT $?" >> work/assemble2/$1.log
