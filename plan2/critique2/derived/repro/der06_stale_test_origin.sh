#!/usr/bin/env bash
# A mutation that slice 1's NEWER plan tree kills and slice 2's whole suite (4,210 tests) does not:
# widen (0xFFA0, 0xFFA0) to (0xFFA0, 0xFFA1) in figures.py (U+FFA1 draws a letter, so it is no blank).
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived
PY=$D/../../sandbox2/analyst-iv-diagnose/.venv/bin/python
for tree in s1tree_d9a69071 s1tree_0f35ba63; do
  rm -rf $D/repro/_m && mkdir $D/repro/_m && cp -r $D/$tree/analyst-iv $D/repro/_m/ && cd $D/repro/_m/analyst-iv
  sed -i 's/(0xFFA0, 0xFFA0),/(0xFFA0, 0xFFA1),/' src/analyst_iv/figures.py
  echo "$tree (slice 1 tests/test_figures.py):"; PYTHONPATH=$PWD/src:$PWD $PY -m pytest -q -p no:cacheprovider tests/test_figures.py 2>&1 | tail -2
done
# slice 2, whole suite, about 4 minutes (run once, result: 4210 passed):
#   cp -r $D/plan_tree/analyst-iv-diagnose /tmp/m2 && cd /tmp/m2 && sed -i 's/(0xFFA0, 0xFFA0),/(0xFFA0, 0xFFA1),/' src/analyst_iv_diagnose/figures.py
#   PYTHONPATH=$PWD/src:$PWD $PY -m pytest -q -p no:cacheprovider -x tests
