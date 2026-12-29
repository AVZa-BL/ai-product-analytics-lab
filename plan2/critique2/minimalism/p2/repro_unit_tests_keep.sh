#!/bin/bash
# Verdict "keep" for test_lifecycle.py and test_events.py: mutant 0 of each writers' list survives the
# 10 (resp. 16) other test files that execute the module (about 6.5 minutes each under load).
# Result recorded: r31_life.json[0] and r26_ev.json[0] status SURVIVED (1098 and 1433 passed).
H=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism/p2
rm -rf "$H/B" "$H/C"; mkdir "$H/B" "$H/C"
for d in B C; do (cd "$H/../copy" && tar cf - --exclude=__pycache__ analyst-iv-diagnose) | (cd "$H/$d" && tar xf -); done
rm -f "$H/r31_life.json" "$H/r26_ev.json"
python3 "$H/harness.py" "$H/B/analyst-iv-diagnose" "$H/m31_life.json" "$(cat $H/life.files)" "$H/r31_life.json" 0 &
python3 "$H/harness.py" "$H/C/analyst-iv-diagnose" "$H/m26_ev.json" "$(cat $H/ev.files)" "$H/r26_ev.json" 0 &
wait
