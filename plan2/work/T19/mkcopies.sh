#!/bin/bash
# private copies of the project (no venv) for the hand-made changes
P=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
rm -rf $P/work/T19/mut
mkdir -p $P/work/T19/mut
for w in 0 1 2 3; do
  mkdir -p $P/work/T19/mut/w$w
  (cd $P/sandbox2/analyst-iv-diagnose && tar cf - --exclude=.venv --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache .) | (cd $P/work/T19/mut/w$w && tar xf -)
done
