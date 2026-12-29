#!/bin/bash
# Reproduces MIN-01 and MIN-02: the two definitions are read by no production code; with them and
# their tests deleted the affected test files and ruff still pass (the whole suite: 4206 passed,
# see p2/A.out, 4210 minus the 4 rows of the deleted test).
set -e
H=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism
V=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin
R=$H/p2/R; rm -rf "$R"; mkdir -p "$R"
(cd "$H/copy" && tar cf - --exclude=__pycache__ analyst-iv-diagnose) | (cd "$R" && tar xf -)
P=$R/analyst-iv-diagnose
echo "--- uses in src before the cut (definition excluded)"
grep -rn --include=*.py -w 'evidence_level' "$P/src" | grep -v '_evidence_level'
grep -rn --include=*.py -w 'CONDITION_TEXTS' "$P/src"
python3 "$H/p2/apply_cuts.py" "$P"
echo "--- uses after the cut"
grep -rn --include=*.py -w -e 'evidence_level' -e 'CONDITION_TEXTS' "$P/src" "$P/tests" | grep -v '_evidence_level' || echo none
cd "$P"
$V/ruff check --no-cache src tests | tail -2
PYTHONPATH=$P/src $V/python -B -m pytest -q -p no:cacheprovider tests/test_events.py tests/test_gate_states.py tests/test_tables.py tests/test_log_pipeline.py 2>&1 | tail -2
