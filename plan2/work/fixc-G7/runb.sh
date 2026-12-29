#!/bin/bash
W=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G7
export PYTEST_ADDOPTS='-p no:cacheprovider'
PYTHON=/usr/bin/python3
F=verify_binding.py
declare -A OLD NEW
OLD[m1]='    elif written != (allowed := _installs_allowed(reading)):'
NEW[m1]='    elif False and written != (allowed := _installs_allowed(reading)):'
OLD[m2]='    return "daily" if stats else "none"'
NEW[m2]='    return "none" if stats else "daily"'
OLD[m3]='    return "daily" if stats else "none"'
NEW[m3]='    return "none"'
OLD[m4]='    return "daily" if stats else "none"'
NEW[m4]='    return "daily"'
for m in m1 m2 m3 m4; do
  for d in full cut; do
    echo "== $m on $d"
    python3 -I $W/mutrun.py $W/$d $F "${OLD[$m]}" "${NEW[$m]}" tests/test_rules.py tests/test_retention_words.py
  done
done
echo "== baseline cut: completeness"
cd $W/cut && PYTHONPATH=$W/cut/src /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python -m pytest -q --tb=short tests/test_completeness.py 2>&1 | tail -25
echo done
